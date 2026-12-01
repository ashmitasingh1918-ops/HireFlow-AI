
import json
import os

from google import genai
from dotenv import load_dotenv

from tools.candidate_tools import create_candidate

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "models/gemini-3.8-flash"


def run_candidate_agent(user_request):

    prompt = f"""
    You are HireFlow's Candidate Registration Assistant.

    Understand the recruiter's request and extract these fields:

    - name
    - email
    - skills
    - experience
    - resume_filename

    Return ONLY valid JSON.
    Do not include markdown or explanations.

    If resume_filename is not provided, use null.
    Skills should be returned as a JSON array of strings.

    Recruiter's request:
    {user_request}
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        candidate_details = json.loads(response.text)

        required_fields = [
            "name",
            "email",
            "skills",
            "experience"
        ]

        for field in required_fields:
            if not candidate_details.get(field):
                return {
                    "success": False,
                    "message": f"Missing candidate information: {field}"
                }

        # Convert skills list into a database-compatible string
        if isinstance(candidate_details["skills"], list):
            candidate_details["skills"] = ", ".join(
                candidate_details["skills"]
            )

        result = create_candidate(**candidate_details)

        return result

    except json.JSONDecodeError:
        return {
            "success": False,
            "message": "Could not understand the candidate details."
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Candidate Agent error: {str(error)}"
        }
