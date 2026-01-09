import google.generativeai as genai
import pandas as pd
import os

# --------------------------------------------------
# GEMINI CONFIGURATION
# --------------------------------------------------
# Make sure you have set:
# export GOOGLE_API_KEY="your_key_here"  (Mac/Linux)
# setx GOOGLE_API_KEY "your_key_here"    (Windows)

genai.configure(api_key=os.getenv("AIzaSyCiNmk5vA7wf28B1lcPWuSwcxTDfIi1lfQ"))

# Use a stable & supported Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")

# --------------------------------------------------
# AI RESPONSE FUNCTION
# --------------------------------------------------
def get_ai_response(question: str, data: pd.DataFrame) -> str:
    summary = data.describe(include="all").to_string()

    prompt = f"""
You are an AI assistant for Kochi Metro Rail Limited (KMRL).

Passenger dataset summary:
{summary}

User question:
{question}

Explain clearly in simple English.
"""

    response = model.generate_content(prompt)
    return response.text
