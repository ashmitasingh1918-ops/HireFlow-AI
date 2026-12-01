
from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

print("Available Gemini models:\n")

for model in client.models.list():
    actions = getattr(model, "supported_actions", [])
    
    if "generateContent" in actions:
        print(model.name)
