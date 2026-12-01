
import json
from google import genai
from dotenv import load_dotenv
import os

from tools.job_tools import create_job

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "models/gemini-3.5-flash-lite"


def run_job_agent(user_request):

    prompt = f"""
    You are HireFlow's Job Creation Assistant.

    Understand the recruiter's request and extract:
    - title
    - department
    - experience_level
    - required_skills
    - job_description

    Return only valid JSON with these five fields.
    Do not include markdown.

    Recruiter's request:
    {user_request}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    try:
        job_details = json.loads(response.text)

        required_fields = [
            "title",
            "department",
            "experience_level",
            "required_skills",
            "job_description"
        ]

        if not all(job_details.get(field) for field in required_fields):
            return {
                "success": False,
                "message": "Some job details are missing."
            }

        # Convert skills list into a database-friendly string
        if isinstance(job_details["required_skills"], list):
            job_details["required_skills"] = ", ".join(
                job_details["required_skills"]
            )

        result = create_job(**job_details)

        return result

    except (json.JSONDecodeError, TypeError) as error:
        return {
            "success": False,
            "message": f"Could not process job details: {error}"
        }
