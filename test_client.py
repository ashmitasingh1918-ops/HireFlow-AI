
from utils.gemini_client import generate_response

prompt = "Explain what an AI agent is in two simple sentences."

result = generate_response(prompt)

print("\nGemini Response:")
print(result)
