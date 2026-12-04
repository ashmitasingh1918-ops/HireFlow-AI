
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")
load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
_client = None


def get_gemini_client():
    """Lazily initialize and return the Gemini API client."""
    global _client

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from environment or .env")

    if _client is None:
        _client = genai.Client(api_key=api_key)

    return _client


def generate_response(prompt):
    """Generate a response using Gemini with retry handling."""
    client = get_gemini_client()

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            return response.text

        except errors.APIError as error:
            if error.code == 503 and attempt < 2:
                print("Gemini is temporarily busy. Retrying...")
                time.sleep(2 ** (attempt + 1))
            else:
                raise

    raise RuntimeError("Gemini could not respond after 3 attempts.")
