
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

        # Validate Gemini response
        raw_response = response.text

        if not raw_response or not raw_response.strip():
            return {
                "success": False,
                "message": "Gemini returned an empty response."
            }

        raw_response = raw_response.strip()

        # Remove Markdown code fences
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

        # Convert list fields into strings
        for field in ["skills", "projects", "certifications"]:
            if isinstance(candidate.get(field), list):
                candidate[field] = ", ".join(candidate[field])

        candidate["resume_filename"] = os.path.basename(file_path)

        # Check for existing candidate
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
                phone=candidate.get("phone"),
                education=candidate.get("education"),
                projects=candidate.get("projects"),
                certifications=candidate.get("certifications")
            )

            return {
                "success": update_result["success"],
                "message": update_result["message"],
                "candidate_id": existing_candidate["id"],
                "candidate_details": candidate
            }

        # Create new candidate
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
