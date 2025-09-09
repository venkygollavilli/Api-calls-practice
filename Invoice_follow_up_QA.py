import glob    #helps to read files matching patterns on disk.
import os      #The io module in Python provides tools to work with streams (like files, memory buffers, etc.).
import re       #Cleaning OCR text (remove junk + normalize spaces)andCleaning LLM output (remove unwanted extra symbols).
import json     #lets you convert between Python objects and JSON strings (JavaScript Object Notation).
import logging   #lets you output debug/information messages to a log file or console.
from datetime import datetime #for manipulating dates.

from fastapi import FastAPI, File, Request, UploadFile #related imports are for building the web API service.
from fastapi.responses import JSONResponse #sends the extracted invoice as JSON response to the client.
from pdf2image import convert_from_bytes   #handle PDF-to-image conversion and OCR (text extraction from images).
import pytesseract   #take an image and convert it into text.
from PIL import Image, ImageEnhance, ImageFilter #opening, editing, and saving images in many formats
import ollama  #interface to a large language model (LLM) for processing extracted text.
import uvicorn   #runs your FastAPI server.


# Configure logging with rotation to limit file size (optional)
logging.basicConfig(
    filename="invoice_extractor.log",  
    level=logging.DEBUG,               
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI()

INVOICE_FOLDER = "invoices"
os.makedirs(INVOICE_FOLDER, exist_ok=True)
#This improves image clarity for OCR.
def preprocess_image(image: Image.Image) -> Image.Image:
    image = image.convert('L')  # Grayscale
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(2)  # Boost contrast
    image = image.filter(ImageFilter.SHARPEN)  # Sharpen text
    return image

def clean_ocr_text(text: str) -> str:
    text = text.replace('\n ', '\n')   # Fix incorrect line breaks
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)   # Remove non-ASCII junk
    text = re.sub(r'\s+', ' ', text)     # Normalize whitespace 
    return text.strip()

def extract_json_from_response(llm_output: str) -> str:
    json_start = llm_output.find('{')
    json_end = llm_output.rfind('}')
    if json_start == -1 or json_end == -1 or json_end < json_start:
        raise ValueError("No JSON object found in LLM output")
    json_str = llm_output[json_start:json_end+1]
    json_str = re.sub(r'``````', '', json_str).strip()
    return json_str

def fix_llm_bad_numbers(json_str: str) -> str:
    """
    Cleans LLM output string so it can be parsed as JSON.
    - Removes percent signs from numbers
    - Replaces invalid numbers containing letters with null
    """
    # Remove percent signs from numbers (e.g. 5% -> 5)
    json_str = re.sub(r'(\d+(?:\.\d+)?)%', r'\1', json_str)
    # Replace numbers with letters (e.g. 2342.H6, 22.A3) with null
    json_str = re.sub(r':\s*-?\d*\.?\d*[A-Za-z]+\d*\s*,', ': null,', json_str)
    json_str = re.sub(r':\s*-?\d+[A-Za-z]+\d*\s*,', ': null,', json_str)
    return json_str

def validate_and_fix_data(data: dict) -> dict:
    def parse_date(date_str):
        if not date_str:
            return None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime("%Y-%m-%d")
            except Exception:
                continue
        return None

    def percent_to_float(value):
        if isinstance(value, str) and '%' in value:
            try:
                return float(value.strip().replace('%',''))
            except:
                return None
        return value

    data["invoice_date"] = parse_date(data.get("invoice_date"))
    data["due_date"] = parse_date(data.get("due_date"))

    tax = data.get("tax", {})
    for key in ["cgst", "sgst", "vat", "total_tax"]:
        tax[key] = percent_to_float(tax.get(key))
    data["tax"] = tax

    items = data.get("items", [])
    for item in items:
        if "rate" in item:
            item["rate"] = percent_to_float(item["rate"])
        if "quantity" in item:
            try:
                item["quantity"] = float(item["quantity"])
            except Exception:
                item["quantity"] = None
        if "amount" in item:
            try:
                item["amount"] = float(item["amount"])
            except Exception:
                item["amount"] = None
    data["items"] = items

    if "total_amount" in data:
        try:
            data["total_amount"] = float(data["total_amount"])
        except Exception:
            data["total_amount"] = None

    return data

def get_invoice_json(pdf_text: str) -> str:
    prompt = (
        "Extract invoice information and return only a valid JSON object.\n\n"
        "Required fields:\n"
        "- invoice_number\n"
        "- invoice_date (YYYY-MM-DD, or null)\n"
        "- due_date (YYYY-MM-DD, or null)\n"
        "- vendor_name\n"
        "- buyer_name\n"
        "- items (array of objects: description, quantity, rate, amount)\n"
        "- total_amount\n"
        "- tax (cgst, sgst, vat, or total_tax if available)\n\n"
        "Optional fields:\n"
        "- purchase_order_number\n"
        "- payment_terms\n"
        "- bank_details (account_holder, bank_name, account_number, branch, ifsc_code)\n\n"
        "Rules:\n"
        "1. Always return strict JSON with keys exactly as written.\n"
        "2. If a field is missing, set its value to null.\n"
        "3. Dates → YYYY-MM-DD, numbers → floats (no currency symbols), convert percentage strings like '5%' to numbers.\n"
        "4. Do not include explanations or text outside the JSON.\n"
        "5. All numeric fields must be pure numbers with no % signs or letters; set them to null if invalid.\n\n"
        f"Invoice Text:\n{pdf_text}"
    )
    response = ollama.chat(
        model="llama2",
        messages=[{"role": "user", "content": prompt}]
    )
    return response["message"]["content"]

def save_invoice_json(invoice_json: dict) -> str:
    invoice_number = invoice_json.get("invoice_number", "unknown_invoice").replace("/", "-").replace(" ", "_")
    filename = os.path.join(INVOICE_FOLDER, f"{invoice_number}.json")
    with open(filename, "w") as f:
        json.dump(invoice_json, f, indent=2)
    abs_path = os.path.abspath(filename)
    logging.info(f"Saved invoice JSON to: {abs_path}")
    print(f"Saved invoice JSON to: {abs_path}")
    return filename

def load_invoice_dict() -> dict:
    invoice_files = glob.glob(os.path.join(INVOICE_FOLDER, "*.json"))
    invoice_dict = {}
    for filepath in invoice_files:
        with open(filepath, "r") as f:
            data = json.load(f)
            inv_num = data.get("invoice_number")
            if inv_num:
                invoice_dict[inv_num] = data
    return invoice_dict

@app.post("/extract_invoice")
async def extract_invoice(file: UploadFile = File(...)):
    try:
        pdf_bytes = await file.read()
        images = convert_from_bytes(pdf_bytes)

        ocr_text = ""
        for image in images:
            processed_image = preprocess_image(image)
            ocr_text += pytesseract.image_to_string(processed_image, lang='eng', config='--psm 6') + "\n"

        clean_text = clean_ocr_text(ocr_text)

        logging.debug("OCR Extracted Text:\n%s", clean_text)

        invoice_json_str = get_invoice_json(clean_text).strip()

        logging.debug("LLM Raw Output:\n%s", invoice_json_str)

        try:
            cleaned_json_str = extract_json_from_response(invoice_json_str)
            cleaned_json_str = fix_llm_bad_numbers(cleaned_json_str)    # Clean bad numbers and %
            invoice_json = json.loads(cleaned_json_str)
        except Exception as e:
            logging.error(f"JSON decode error: {str(e)} - Raw LLM output: {invoice_json_str}")
            return JSONResponse(status_code=500,
                                content={"error": f"JSON decode error: {str(e)}", "llm_raw_output": invoice_json_str})

        invoice_json = validate_and_fix_data(invoice_json)
        save_invoice_json(invoice_json)

        return JSONResponse(content=invoice_json)

    except Exception as e:
        logging.error("Error during extraction: %s", str(e))
        return JSONResponse(status_code=500, content={"error": str(e)})

conversation_history = []

@app.post("/chat")
async def chat(request: Request):
    global conversation_history
    data = await request.json()
    question = data.get("question")
    if not question:
        return JSONResponse(status_code=400, content={"error": "Missing question field"})

    invoices = list(load_invoice_dict().values())
    logging.debug(f"Loaded invoices for chat: {json.dumps(invoices, indent=2)}")
    print(f"Loaded invoices for chat: {json.dumps(invoices, indent=2)}")

    prompt = (
        "Conversation so far:\n" +
        "\n".join([f"User: {q}\nBot: {a}" for q, a in conversation_history]) +
        f"\n\nInvoice data to reference:\n{json.dumps(invoices)}\n\n" +
        f"User's new question: {question}\n" +
        "Answer ONLY using the above invoice data. If not found, respond you don't know."
    )

    response = ollama.chat(
        model="llama2",
        messages=[{"role": "user", "content": prompt}]
    )
    answer = response["message"]["content"]
    conversation_history.append((question, answer))
    if len(conversation_history) > 10:
        conversation_history = conversation_history[-10:]
    return JSONResponse({"answer": answer, "history": conversation_history})

if __name__ == "__main__":
    uvicorn.run("Invoice_follow_up_QA:app", host="0.0.0.0", port=8000, reload=True)

# Output:-
# Loaded invoices for chat: [
#   {
#     "invoice_number": "e281962521",
#     "invoice_date": null,
#     "vendor_name": "Thalassery Co-Op Mart Super Market",
#     "bank_details": {
#       "account_holder": "Marketing",
#       "bank_name": null,
#       "account_number": "28? _ ",
#       "branch": null,
#       "ifsc_code": "0078 TELICHERRY BRANCH & SISLOOO"
#     },
#     "buyer_name": "Bm 19 ian _ - eta 4 My ma Pe rt ence eee aes a ala < aaa ' ",
#     "items": [
#       {
#         "description": "Le lcomty Bry Extra Long Re",
#         "quantity": null,
#         "rate": "20/-",
#         "amount": "5190070"
#       },
#       {
#         "description": "Waring",
#         "quantity": null,
#         "rate": null,
#         "amount": "893.00"
#       }
#     ],
#     "total_amount": "1174.00",
#     "tax": {
#       "cgst": null,
#       "sgst": null,
#       "total_tax": "NIL"
#     },
#     "payment_terms": null
#   },
#   {
#     "invoice_number": "171897",
#     "invoice_date": "2023-02-07",
#     "due_date": "2023-03-14",
#     "vendor_name": "Kersh",
#     "buyer_name": "x Kersh",
#     "items": [
#       {
#         "description": "COCONUT Olt - 11",
#         "quantity": 7.0,
#         "rate": 395.2,
#         "amount": 507.0
#       },
#       {
#         "description": "COCONUT Olt - S00ML POUCH",
#         "quantity": 7.0,
#         "rate": 395.2,
#         "amount": 546.0
#       }
#     ],
#     "total_amount": 1046.4,
#     "tax": {
#       "cgst": 2.5,
#       "sgst": 0,
#       "vat": 0,
#       "total_tax": 2500
#     }
  
