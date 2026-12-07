import json
import os
import re
import time

from google.genai import errors

from tools.candidate_tools import (
    create_candidate,
    get_candidate_by_email,
)
from utils.gemini_client import get_gemini_client
from utils.resume_parser import extract_resume_text

MODEL_NAME = "models/gemini-3.5-flash-lite"
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PLACEHOLDER_VALUES = {"null", "none", "n/a", "na", "unknown", "not provided", "not specified"}

DOMAIN_CATEGORIES = {
    "frontend development": "Frontend Development",
    "frontend": "Frontend Development",
    "backend development": "Backend Development",
    "backend": "Backend Development",
    "full stack development": "Full Stack Development",
    "full-stack development": "Full Stack Development",
    "fullstack development": "Full Stack Development",
    "full stack": "Full Stack Development",
    "data science": "Data Science",
    "artificial intelligence / machine learning": "Artificial Intelligence / Machine Learning",
    "artificial intelligence": "Artificial Intelligence / Machine Learning",
    "machine learning": "Artificial Intelligence / Machine Learning",
    "ai / ml": "Artificial Intelligence / Machine Learning",
    "ai/ml": "Artificial Intelligence / Machine Learning",
    "cybersecurity": "Cybersecurity",
    "cyber security": "Cybersecurity",
    "devops / cloud": "DevOps / Cloud",
    "devops": "DevOps / Cloud",
    "cloud": "DevOps / Cloud",
    "mobile development": "Mobile Development",
    "mobile": "Mobile Development",
    "other": "Other",
}

EXPERIENCE_LEVEL_CATEGORIES = {
    "fresher": "Fresher",
    "entry level": "Fresher",
    "entry-level": "Fresher",
    "junior": "Junior",
    "experienced": "Experienced",
    "mid": "Experienced",
    "senior": "Experienced",
}

COMPLETENESS_FIELDS = (
    "name",
    "email",
    "phone",
    "skills",
    "education",
    "experience",
    "qualifications",
    "projects",
    "certifications",
)


def to_text(value):
    """Convert Gemini values into SQLite-compatible text."""
    if value is None:
        return None

    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned or None

    if isinstance(value, list):
        items = [
            str(item).strip()
            for item in value
            if item is not None and str(item).strip()
        ]
        return ", ".join(items) if items else None

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)

    cleaned = str(value).strip()
    return cleaned or None


def _is_meaningful(value):
    if not value:
        return False
    return str(value).strip().lower() not in PLACEHOLDER_VALUES


def normalize_primary_domain(value):
    """Normalize primary technical domain into a supported category or Unknown."""
    text = to_text(value)
    if not _is_meaningful(text):
        return "Unknown"
    return DOMAIN_CATEGORIES.get(text.strip().lower(), "Other")


def normalize_experience_level(value):
    """Normalize experience level into Fresher, Junior, Experienced, or Unknown."""
    text = to_text(value)
    if not _is_meaningful(text):
        return "Unknown"
    return EXPERIENCE_LEVEL_CATEGORIES.get(text.strip().lower(), "Unknown")


def calculate_profile_completeness(candidate):
    """Calculate profile completeness percentage (0-100) across 9 core fields."""
    filled = sum(
        1 for field in COMPLETENESS_FIELDS if _is_meaningful(candidate.get(field))
    )
    return round((filled / len(COMPLETENESS_FIELDS)) * 100)


def _clean_json_text(raw_response):
    text = raw_response.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text.replace("```json", "", 1)
        if text.endswith("```"):
            text = text.rsplit("```", 1)[0]
    return text.strip()


def _validate_candidate_fields(candidate):
    """Validate required fields extracted from a resume."""
    name = candidate.get("name")
    email = candidate.get("email")
    skills = candidate.get("skills")
    experience = candidate.get("experience")
    education = candidate.get("education")
    qualifications = candidate.get("qualifications")

    if not _is_meaningful(name):
        return False, "Missing or invalid candidate full name."

    if not _is_meaningful(email) or not EMAIL_PATTERN.match(email.strip()):
        return False, "Missing or invalid candidate email address."

    if not _is_meaningful(skills):
        return False, "Incomplete resume: missing candidate skills."

    if not any(_is_meaningful(val) for val in (experience, education, qualifications)):
        return False, "Incomplete resume: missing experience, education, or qualifications."

    return True, None


def _extract_candidate_with_gemini(resume_text):
    prompt = f"""
You are HireFlow AI's Bulk Resume Intake Agent.

Extract structured candidate information from this resume.

Return ONLY valid JSON with these fields:
name, email, phone, skills, education, experience, qualifications, projects, certifications, primary_domain, experience_level.

Rules:
- name: candidate's full name as a string.
- email: candidate's email address as a string.
- phone: candidate's phone number as a string, or null if absent.
- skills: JSON array of technical/professional skill strings.
- education: concise summary of degrees, universities/colleges, and grades.
- experience: concise summary of work experience and internships.
- qualifications: concise summary of key academic/professional qualifications, certifications, or eligibility highlights.
- projects: JSON array of project strings, or null if absent.
- certifications: JSON array of certification strings, or null if absent.
- primary_domain: choose the best match from ["Frontend Development", "Backend Development", "Full Stack Development", "Data Science", "Artificial Intelligence / Machine Learning", "Cybersecurity", "DevOps / Cloud", "Mobile Development", "Other"], or "Unknown" if uncertain.
- experience_level: classify strictly from resume evidence as one of ["Fresher", "Junior", "Experienced"], or "Unknown" if uncertain or unavailable.
- Use null if a field is unavailable.
- Do not invent information.
- Do not include markdown or explanations.

RESUME:
{resume_text}
"""

    client = get_gemini_client()
    response = None
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            break
        except errors.APIError as error:
            if getattr(error, "code", None) == 503 and attempt < 2:
                time.sleep(2 ** (attempt + 1))
            else:
                raise

    raw_response = getattr(response, "text", None)
    if not raw_response or not raw_response.strip():
        raise ValueError("Gemini returned an empty response.")

    cleaned = _clean_json_text(raw_response)
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("Gemini did not return a JSON object.")

    return parsed


def _process_single_intake(file_path, original_filename=None, seen_emails=None):
    """Extract, validate, deduplicate, and save a single resume."""
    filename = original_filename or os.path.basename(str(file_path))

    extracted = extract_resume_text(file_path)
    if not extracted["success"]:
        return {
            "status": "failed",
            "filename": filename,
            "reason": extracted["message"],
        }

    try:
        raw_candidate = _extract_candidate_with_gemini(extracted["text"])

        candidate = {
            "name": to_text(raw_candidate.get("name")),
            "email": to_text(raw_candidate.get("email")),
            "phone": to_text(raw_candidate.get("phone")),
            "skills": to_text(raw_candidate.get("skills")),
            "education": to_text(raw_candidate.get("education")),
            "experience": to_text(raw_candidate.get("experience")),
            "qualifications": to_text(raw_candidate.get("qualifications")),
            "projects": to_text(raw_candidate.get("projects")),
            "certifications": to_text(raw_candidate.get("certifications")),
            "primary_domain": normalize_primary_domain(raw_candidate.get("primary_domain")),
            "experience_level": normalize_experience_level(raw_candidate.get("experience_level")),
            "resume_filename": filename,
        }
        candidate["profile_completeness"] = calculate_profile_completeness(candidate)

        is_valid, validation_error = _validate_candidate_fields(candidate)
        if not is_valid:
            return {
                "status": "failed",
                "filename": filename,
                "reason": validation_error,
            }

        normalized_email = candidate["email"].strip().lower()
        candidate["email"] = normalized_email

        if seen_emails is not None and normalized_email in seen_emails:
            return {
                "status": "duplicate",
                "filename": filename,
                "email": normalized_email,
                "name": candidate["name"],
                "existing_candidate_id": seen_emails[normalized_email],
                "message": f"Duplicate resume in upload batch ({normalized_email}).",
            }

        existing_candidate = get_candidate_by_email(normalized_email)
        if existing_candidate:
            if seen_emails is not None:
                seen_emails[normalized_email] = existing_candidate["id"]
            return {
                "status": "duplicate",
                "filename": filename,
                "email": normalized_email,
                "name": candidate["name"],
                "existing_candidate_id": existing_candidate["id"],
                "message": f"Candidate with email {normalized_email} already exists (ID #{existing_candidate['id']}).",
            }

        database_result = create_candidate(**candidate)
        if seen_emails is not None:
            seen_emails[normalized_email] = database_result["candidate_id"]

        return {
            "status": "registered",
            "filename": filename,
            "candidate_id": database_result["candidate_id"],
            "candidate_details": candidate,
            "database_result": database_result,
        }

    except json.JSONDecodeError as error:
        return {
            "status": "failed",
            "filename": filename,
            "reason": f"Invalid JSON returned by Gemini: {error}",
        }

    except Exception as error:
        return {
            "status": "failed",
            "filename": filename,
            "reason": f"Resume intake error: {str(error)}",
        }


def run_bulk_resume_intake(files):
    """
    Process multiple uploaded PDF resumes in a single batch.
    Extracts candidate details, skips duplicate emails (case-insensitive),
    saves new valid candidates, and isolates per-file failures.
    """
    seen_emails = {}
    registered_candidates = []
    duplicates = []
    failed = []
    results = []

    for item in files:
        if isinstance(item, dict):
            file_path = item.get("file_path")
            filename = item.get("filename") or (
                os.path.basename(str(file_path)) if file_path else "unknown"
            )
            pre_failed_reason = item.get("pre_failed_reason")
        elif isinstance(item, (tuple, list)):
            file_path, filename = item[0], item[1]
            pre_failed_reason = None
        else:
            file_path = item
            filename = os.path.basename(str(item))
            pre_failed_reason = None

        if pre_failed_reason:
            outcome = {
                "status": "failed",
                "filename": filename,
                "reason": pre_failed_reason,
            }
        else:
            outcome = _process_single_intake(
                file_path=file_path,
                original_filename=filename,
                seen_emails=seen_emails,
            )

        results.append(outcome)

        if outcome["status"] == "registered":
            details = outcome["candidate_details"]
            registered_candidates.append(
                {
                    "filename": filename,
                    "candidate_id": outcome["candidate_id"],
                    "name": details["name"],
                    "email": details["email"],
                    "phone": details.get("phone"),
                    "skills": details.get("skills"),
                    "education": details.get("education"),
                    "experience": details.get("experience"),
                    "qualifications": details.get("qualifications"),
                    "primary_domain": details.get("primary_domain"),
                    "experience_level": details.get("experience_level"),
                    "profile_completeness": details.get("profile_completeness"),
                }
            )
        elif outcome["status"] == "duplicate":
            duplicates.append(
                {
                    "filename": filename,
                    "name": outcome.get("name"),
                    "email": outcome.get("email"),
                    "existing_candidate_id": outcome.get("existing_candidate_id"),
                    "message": outcome["message"],
                }
            )
        else:
            failed.append(
                {
                    "filename": filename,
                    "reason": outcome.get("reason", "Unknown resume processing error."),
                }
            )

    total_uploaded = len(results)
    registered_count = len(registered_candidates)
    duplicate_count = len(duplicates)
    failed_count = len(failed)

    return {
        "success": True,
        "message": (
            f"Processed {total_uploaded} resume(s): "
            f"{registered_count} registered, "
            f"{duplicate_count} duplicate(s) skipped, "
            f"{failed_count} failed."
        ),
        "summary": {
            "total_uploaded": total_uploaded,
            "registered_count": registered_count,
            "duplicate_count": duplicate_count,
            "failed_count": failed_count,
        },
        "registered_candidates": registered_candidates,
        "duplicates": duplicates,
        "failed": failed,
        "results": results,
    }


def run_resume_agent(file_path, original_filename=None):
    """Single-resume intake wrapper preserved for backwards compatibility."""
    outcome = _process_single_intake(
        file_path=file_path,
        original_filename=original_filename,
    )

    if outcome["status"] == "registered":
        return {
            "success": True,
            "status": "registered",
            "candidate_id": outcome["candidate_id"],
            "candidate_details": outcome["candidate_details"],
            "database_result": outcome["database_result"],
        }

    if outcome["status"] == "duplicate":
        return {
            "success": True,
            "status": "duplicate",
            "message": outcome["message"],
            "candidate_id": outcome["existing_candidate_id"],
        }

    return {
        "success": False,
        "status": "failed",
        "message": outcome["reason"],
    }
