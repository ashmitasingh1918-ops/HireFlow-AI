
import json
import os

from google import genai
from dotenv import load_dotenv

from utils.resume_parser import extract_resume_text
from tools.candidate_tools import (
    create_candidate,
    get_candidate_by_email,
    update_candidate_by_email
)

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "models/gemini-3.5-flash-lite"


def to_text(value):
    """Convert Gemini values into SQLite-compatible text."""
    if value is None:
        return None

    if isinstance(value, str):
        return value.strip()

    if isinstance(value, list):
        return ", ".join(
            str(item).strip()
            for item in value
            if item is not None
        )

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)

    return str(value)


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
- Projects must be an array of strings.
- Certifications must be an array of strings.
- Education must summarize degrees, universities and grades.
- Experience should summarize internships and work experience.
- Use null if a field is unavailable.
- Do not invent information.

RESUME:
{extracted['text']}
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        raw_response = response.text

        if not raw_response or not raw_response.strip():
            return {
                "success": False,
                "message": "Gemini returned an empty response."
            }

        raw_response = raw_response.strip()

        if raw_response.startswith("```"):
            raw_response = raw_response.replace("```json", "", 1)
            raw_response = raw_response.replace("```", "").strip()

        candidate = json.loads(raw_response)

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

        # Normalize every field that will be stored in SQLite.
        database_fields = [
            "name",
            "email",
            "phone",
            "skills",
            "experience",
            "education",
            "projects",
            "certifications"
        ]

        for field in database_fields:
            candidate[field] = to_text(candidate.get(field))

        candidate["resume_filename"] = os.path.basename(file_path)

        # Check whether candidate already exists.
        existing_candidate = get_candidate_by_email(
            candidate["email"]
        )

        if existing_candidate:

            update_result = update_candidate_by_email(
                email=candidate["email"],
                name=candidate["name"],
                skills=candidate["skills"],
                experience=candidate["experience"],
                resume_filename=candidate["resume_filename"],
                phone=candidate["phone"],
                education=candidate["education"],
                projects=candidate["projects"],
                certifications=candidate["certifications"]
            )

            return {
                "success": update_result["success"],
                "message": update_result["message"],
                "candidate_id": existing_candidate["id"],
                "candidate_details": candidate
            }

        # Create new candidate.
        database_result = create_candidate(**candidate)

        return {
            "success": True,
            "candidate_details": candidate,
            "database_result": database_result
        }

    except json.JSONDecodeError as error:
        return {
            "success": False,
            "message": f"Invalid JSON returned by Gemini: {error}"
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Resume Agent error: {str(error)}"
        }
