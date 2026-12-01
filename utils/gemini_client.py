
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=API_KEY)


def generate_response(prompt):
    """Generate a response using Gemini with retry handling."""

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
