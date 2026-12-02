
import json
import os

from google import genai
from dotenv import load_dotenv

from utils.resume_parser import extract_resume_text
from tools.candidate_tools import (
    create_candidate,
    get_candidate_by_email
)

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "models/gemini-3.5-flash-lite"


def run_resume_agent(file_path):

    extracted = extract_resume_text(file_path)

    if not extracted["success"]:
        return extracted

    prompt = f"""
    You are HireFlow AI's Resume Analysis Agent.

    Extract candidate information from this resume.

    Return ONLY valid JSON with these fields:
    name, email, phone, skills, experience,
    education, projects, certifications, resume_filename.

    Rules:
    - Skills must be a JSON array of strings.
    - Education must be a clear summary of degrees, universities,
      graduation years, and grades if available.
    - Projects must be an array of strings containing project names
      and descriptions.
    - Certifications must be an array of strings.
    - Experience should summarize internships and work experience.
    - Use null if a field is unavailable.
    - Do not invent information.
    - resume_filename should contain the PDF filename.
    
    RESUME:
    {extracted['text']}
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        candidate = json.loads(response.text.strip())

        required_fields = [
            "name",
            "email",
            "skills",
            "experience"
        ]

        for field in required_fields:
            if not candidate.get(field):
                return {
                    "success": False,
                    "message": f"Missing candidate information: {field}"
                }

        # Convert list fields into database-friendly strings
        for field in ["skills", "projects", "certifications"]:
            if isinstance(candidate.get(field), list):
                candidate[field] = ", ".join(candidate[field])

        candidate["resume_filename"] = os.path.basename(file_path)

        # Check for an existing candidate using email
        existing_candidate = get_candidate_by_email(
            candidate["email"]
        )

        if existing_candidate:
            return {
                "success": True,
                "message": "Candidate already exists. No duplicate record created.",
                "candidate_details": candidate,
                "existing_candidate_id": existing_candidate["id"]
            }

        # Create candidate if email does not exist
        database_result = create_candidate(**candidate)

        return {
            "success": True,
            "candidate_details": candidate,
            "database_result": database_result
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Resume Agent error: {str(error)}"
        }
