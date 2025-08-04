# D:\codefixer.ai\backend\app\langchain_pipeline.py

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
model = genai.GenerativeModel("models/gemini-1.5-flash")

# Define prompt template
prompt = PromptTemplate.from_template("""
You are an expert Python mentor. Keep it brief.

Issue:
{issue}

Code:
{code}

Respond in format:
Explanation:
Fix:
""")

# LLM call logic
def call_gemini(inputs: dict) -> str:
    prompt_text = prompt.format(**inputs)
    try:
        response = model.generate_content(prompt_text)
        return response.text.strip()
    except Exception as e:
        return f"LLM Error: {str(e)}"

# LangChain Runnable
gemini_chain = RunnableLambda(call_gemini)

def verify_fix(inputs: dict) -> str:
    prompt_text = f"""
You are a code reviewer. Analyze the following Python code issue and verify if the suggested fix resolves it.

Issue:
{inputs["issue"]}

Original Code:
{inputs["code"]}

LLM Suggested Fix:
{inputs["fix"]}

Respond with:
Does it fix the issue? (Yes/No):
Why or why not? (Brief):
"""
    try:
        response = model.generate_content(prompt_text)
        return response.text.strip()
    except Exception as e:
        return f"Verifier Error: {str(e)}"

fix_verifier_chain = RunnableLambda(verify_fix)
