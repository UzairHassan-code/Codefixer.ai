# D:\codefixer.ai\backend\app\llm_helper.py
import sys
print("Running Python from:", sys.executable)

import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
# for m in genai.list_models():
#     print(m.name,m.supported_generation_methods)

model = genai.GenerativeModel("models/gemini-1.5-flash")

def get_llm_response(code_snippet: str, issue: str) -> str:
    prompt = f"""
You are an expert Python mentor. The following code has an issue.

Issue:
{issue}

Original Code:
{code_snippet}

Please respond in this format:

Explanation(1-2 lines only):
<Explain clearly what is wrong>

Fixed Code:
<Show the corrected version of the code>

Respond with ONLY the explanation and the fixed code.
"""
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"LLM Error: {str(e)}"