# backend/utils/gemini_client.py

import os
from google import genai

def is_available() -> bool:
    return bool(os.getenv("GEMINI_API_KEY"))

def generate_text(prompt: str, model: str | None = None) -> str:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("Gemini API key not set.")

    client = genai.Client(api_key=api_key)

    model_name = model or "gemini-2.5-flash"

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )

        if response and response.text:
            return response.text.strip()

        raise RuntimeError("Gemini returned empty response")

    except Exception as e:
        raise RuntimeError("LLM classification failed.") from e