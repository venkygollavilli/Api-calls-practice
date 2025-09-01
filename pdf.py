
# summarizing the pdf using postman
'''
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from PyPDF2 import PdfReader
from transformers import pipeline
import uvicorn

# Initialize FastAPI app
app = FastAPI(title="PDF Summarizer API")

# Load summarization model
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def chunk_text(text, max_tokens=1000):
    """Split text into chunks of ~max_tokens words."""
    words = text.split()
    for i in range(0, len(words), max_tokens):
        yield " ".join(words[i:i + max_tokens])

@app.post("/summarize-pdf/")
async def summarize_pdf(file: UploadFile = File(...)):
    try:
        # Read PDF
        pdf_reader = PdfReader(file.file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "

        print("Extracted text length:", len(text))  # Debug

        if not text.strip():
            return JSONResponse(content={"error": "No text found in PDF"}, status_code=400)

        # Break text into smaller chunks
        chunks = list(chunk_text(text, max_tokens=500))  # 500 words per chunk
        summaries = []

        for chunk in chunks:
            summary = summarizer(
                chunk,
                max_length=200,
                min_length=50,
                do_sample=False
            )
            summaries.append(summary[0]['summary_text'])

        # Combine all summaries into one
        final_summary = " ".join(summaries)

        return {"summary": final_summary}

    except Exception as e:
        print("ERROR:", e)  # Debug
        return JSONResponse(content={"error": str(e)}, status_code=500)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''


#summary pdf that run in terminal
from fastapi import FastAPI, File, UploadFile #for creating the API endpoint.
from fastapi.responses import JSONResponse #send error/summary back as JSON.
from PyPDF2 import PdfReader #to extract text from PDF.
from transformers import pipeline # HuggingFace summarize model
import uvicorn #to run FastApi server
import requests #client to send HTTP request to your own sever
import threading # sever & client run together in one script
import time #small delay to give server time to start
import os

# Initialize FastAPI app
app = FastAPI(title="PDF Summarizer API")

# Load summarization model
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
#summarize Helper
def summarize_text(text: str) -> str:
    max_chunk = 1000
    chunks = [text[i:i+max_chunk] for i in range(0, len(text), max_chunk)]
    summaries = []

    for chunk in chunks:
        summary = summarizer(chunk, max_length=200, min_length=50, do_sample=False)
        summaries.append(summary[0]["summary_text"])

    return " ".join(summaries)

@app.post("/summarize-pdf/")
async def summarize_pdf(file: UploadFile = File(...)):
    try:
        pdf_reader = PdfReader(file.file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "

        if not text.strip():
            return JSONResponse(content={"error": "No text found in PDF"}, status_code=400)

        final_summary = summarize_text(text)

        # Print in terminal also
        print("\n===== FINAL SUMMARY =====\n")
        print(final_summary)
        print("\n=========================\n")

        return {"summary": final_summary}

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


# ================= CLIENT CALL (to run automatically) =================
def run_client(pdf_path="sample.pdf"):
    """Send PDF to our own API and print summary."""
    time.sleep(3)  # wait for server to start
    url = "http://127.0.0.1:8000/summarize-pdf/"
    try:
        with open(pdf_path, "rb") as f:
            files = {"file": f}
            response = requests.post(url, files=files)
        if response.status_code == 200:
            print("\n===== SUMMARY FROM API (Client) =====\n")
            print(response.json()["summary"])
            print("\n=====================================\n")
        else:
            print("Error:", response.json())
    except Exception as e:
        print("Client Error:", str(e))


if __name__ == "__main__":
    # Run API server in background
    server_thread = threading.Thread(
        target=lambda: uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info"),
        daemon=True
    )
    server_thread.start()

    # Run client (send PDF automatically)
    run_client("/home/nineleaps/VS code python/extracting-value-from-ai-in-banking-rewiring-the-enterprise.pdf")  # change your PDF file name here

'''

#OUTPUT-
===== SUMMARY FROM API (Client) =====

The week is broken down into three sections:
 Week 1, 2, 3 and 4.
 Week 1: The goal is to teach students how to use Python.
 Week 2: The goals are to teach them how to work with other programmers.
 Week 3: The Goal is to learn how to manage. Tasks/Assignments:. Psychological, pragmatic, and practical tasks. Structures: tasks/assignments, tasks, assignments, and structures.
 Data: task/assignment, task, assignment, data, task. Scripts: scripts, tasks.
 The goal of the project is to develop a Python program that can be used to solve problems in the Python programming language. The goal is to provide a tool that can help programmers with tasks such as fetching, fetching and fetching Python data.
 Python is a free, open-source program that lets users write their own programs. It is written in Python, a programming language. It can be used to write Python scripts and to print out data from data centers. The code is available in Python 2.3 and 3.
 Python is a programming language for computers.
 It can be used to develop software for data analysis, programming, and programming languages. It is also used to teach people how to use the Python programming language. It was developed by Richard Stallman and colleagues.

'''

