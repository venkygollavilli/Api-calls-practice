

import streamlit as st #Use for buliding UI
import asyncio #To run the application asynchronously
import os #To access enviornment varaibles
import json  # parsing (decoding) this JSON string into a Python dictionary or list.
import re #This ensures that the json.loads() function receives a clean, valid JSON string for parsing.
import aiohttp # for making asynchronous HTTP requests, specifically to the Tavily search API.
import logging
from huggingface_hub import InferenceClient #interact with (LLMs) hosted on Hugging Face Hub
from dotenv import load_dotenv
from typing import List, Tuple, Dict, Any
import requests


# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, 
                    format="%(asctime)s - %(levelname)s - %(message)s",
                    filename='mini.log',
                    filemode='a')
logger = logging.getLogger(__name__)

# Configurable parameters
HF_TOKEN = os.getenv("HF_TOKEN")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_API_URL = "https://api.tavily.com/search"
MODEL_NAME = "deepseek-ai/DeepSeek-R1"

# Initialize HuggingFace Inference client
client = InferenceClient(api_key=HF_TOKEN, provider="fireworks-ai")

SYSTEM_PROMPT = """
You are a research planning expert.
Return ONLY valid JSON EXACTLY in this format and nothing else:

{
  "sub_questions": [
    "What is X?",
    "How does X work?",
    "Why is X important?"
  ]
}

No extra commentary, markdown, or explanation.
"""

@st.cache_data(show_spinner=False) # Used to store function input
def cached_generate_sub_questions(topic: str) -> Tuple[List[str], str]:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Research topic: {topic}"}
    ]
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            max_tokens=500,
        )
        raw_output = completion.choices[0].message["content"]

        match = re.search(r"\{.*?\}", raw_output, re.DOTALL)
        if not match:
            logger.error("No JSON found in model output")
            return [], raw_output
        json_text = match.group(0)
        try:
            data = json.loads(json_text)
            return data.get("sub_questions", []), raw_output
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return [], raw_output
    except requests.exceptions.HTTPError as http_err:
        if "Payment Required" in str(http_err):
            st.error("API quota exceeded: Please upgrade your Hugging Face plan or wait for quota reset.")
            logger.error(f"Quota exceeded error: {http_err}")
            return [], ""
        st.error(f"HTTP error occurred: {http_err}")
        logger.error(f"HTTP error: {http_err}")
        return [], ""
    except Exception as e:
        st.error(f"Error generating sub-questions: {e}")
        logger.error(f"Exception in generate_sub_questions: {e}")
        return [], ""

async def tavily_search(question: str) -> Dict[str, Any]:
    headers = {"Content-Type": "application/json"}
    payload = {
        "api_key": TAVILY_API_KEY,
        "query": question,
        "search_depth": "basic",
        "include_answer": True,
        "max_results": 5,
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(TAVILY_API_URL, headers=headers, json=payload) as resp:
                if resp.status == 200:
                    resp_json = await resp.json()
                    logger.info(f"Search successful for question: {question}")
                    return resp_json
                else:
                    logger.error(f"Tavily API error {resp.status} for question: {question}")
                    return {"answer": f"Tavily API error {resp.status}"}
    except Exception as e:
        logger.error(f"Exception during Tavily search for question '{question}': {e}")
        return {"answer": f"Exception: {e}"}

@st.cache_data(show_spinner=False)
def cached_research_sub_questions(questions: List[str]) -> List[str]:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    answers = loop.run_until_complete(research_sub_questions(questions))
    loop.close()
    return answers

async def research_sub_questions(questions: List[str]) -> List[str]:
    tasks = [tavily_search(q) for q in questions]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    answers = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            error_msg = f"Error researching question: {questions[i]} - {result}"
            answers.append(error_msg)
            logger.error(error_msg)
        else:
            answer = result.get("answer", "No answer found")
            answers.append(answer)
    return answers

@st.cache_data(show_spinner=False)
def cached_synthesize_conclusion(sub_questions: List[str], answers: List[str]) -> str:
    synthesis_prompt = """
You are a research assistant. Based on the following questions and answers,
write a concise and clear conclusion summarizing the overall topic.
Do not include any thoughts or reasoning.
"""
    qa_text = ""
    for q, a in zip(sub_questions, answers):
        qa_text += f"Question: {q}\nAnswer: {a}\n\n"
    full_prompt = synthesis_prompt + qa_text
    messages = [
        {"role": "system", "content": "You are a helpful research summarizer."},
        {"role": "user", "content": full_prompt}
    ]
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            max_tokens=300,
        )
        return completion.choices[0].message["content"]
    except requests.exceptions.HTTPError as http_err:
        if "Payment Required" in str(http_err):
            st.error("API quota exceeded: Please upgrade your Hugging Face plan or wait for quota reset.")
            logger.error(f"Quota exceeded error: {http_err}")
            return "Failed to generate conclusion due to quota limits."
        st.error(f"HTTP error occurred: {http_err}")
        logger.error(f"HTTP error: {http_err}")
        return "Failed to generate conclusion."
    except Exception as e:
        st.error(f"Failed to generate conclusion: {e}")
        logger.error(f"Exception in synthesize_conclusion: {e}")
        return "Failed to generate conclusion."
@st.cache_data(show_spinner=False)
def refine_conclusion(initial_conclusion: str, topic: str) -> str:
    refine_prompt = f"""
You are an expert summarizer. Condense and refine the following conclusion to make it very concise and specifically relevant to the main research topic: "{topic}".
The refine conclusion should be a direct answer to the user's Topic.
Provide direct answer only.
Do not add any new information, just summarize clearly and briefly.

Conclusion:
{initial_conclusion}
"""
    messages = [
        {"role": "system", "content": "You are a precise summarization expert."},
        {"role": "user", "content": refine_prompt}
    ]
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            max_tokens=150,
        )
        return completion.choices[0].message["content"]
    except requests.exceptions.HTTPError as http_err:
        if "Payment Required" in str(http_err):
            st.error("API quota exceeded: Please upgrade your Hugging Face plan or wait for quota reset.")
            logger.error(f"Quota exceeded error: {http_err}")
            return "Failed to refine conclusion due to quota limits."
        st.error(f"HTTP error occurred: {http_err}")
        logger.error(f"HTTP error: {http_err}")
        return "Failed to refine conclusion."
    except Exception as e:
        st.error(f"Failed to refine conclusion: {e}")
        logger.error(f"Exception in refine_conclusion: {e}")
        return "Failed to refine conclusion."

# Streamlit app interface
st.title("Smart Research Assistant")

topic = st.text_input("Enter your research topic:")

if st.button("Generate Research Plan and Conclusion"):
    if not topic.strip():
        st.warning("Please enter a research topic.")
    else:
        with st.spinner("Generating sub-questions..."):
            sub_questions, raw_output = cached_generate_sub_questions(topic)
        st.text_area("Raw model output (JSON)", raw_output, height=300)

        if not sub_questions:
            st.error("Failed to generate sub-questions from model output.")
        else:
            st.subheader("Sub-Questions")
            for i, q in enumerate(sub_questions, 1):
                st.write(f"{i}. {q}")

            with st.spinner("Fetching answers..."):
                answers = cached_research_sub_questions(sub_questions)

            st.subheader("Answers")
            for i, (q, a) in enumerate(zip(sub_questions, answers), 1):
                with st.expander(f"Q{i}: {q}"):
                    st.markdown(a)

            with st.spinner("Synthesizing conclusion..."):
                conclusion = cached_synthesize_conclusion(sub_questions, answers)

            st.subheader("Conclusion")
            st.write(conclusion)

            with st.spinner("Refining conclusion..."):
                refined_conclusion = refine_conclusion(conclusion, topic)

            st.subheader("Refined Conclusion")
            st.write(refined_conclusion)

            # Allow user to download full report
            report = f"Research Topic: {topic}\n\n"
            report += "Sub-Questions:\n"
            for i, q in enumerate(sub_questions, 1):
                report += f"{i}. {q}\n"
            report += "\nAnswers:\n"
            for i, (q, a) in enumerate(zip(sub_questions, answers), 1):
                report += f"{i}. Q: {q}\n   A: {a}\n\n"
            report += "\nInitial Conclusion:\n" + conclusion
            report += "\n\nRefined Conclusion:\n" + refined_conclusion

            st.download_button(
                label="Download Full Report",
                data=report,
                file_name="smart_research_assistant_report.txt",
                mime="text/plain"
            )
