
import json
import os

from google import genai
from dotenv import load_dotenv

from tools.candidate_tools import get_candidate_by_id
from tools.job_tools import get_job_by_id
from tools.evaluation_tools import get_all_evaluations
from tools.email_tools import create_email_draft

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "models/gemini-3.5-flash-lite"


def run_email_agent(candidate_id, job_id):

    candidate = get_candidate_by_id(candidate_id)
    job = get_job_by_id(job_id)

    if not candidate:
        return {"success": False, "message": "Candidate not found."}

    if not job:
        return {"success": False, "message": "Job not found."}

    evaluations = get_all_evaluations()

    evaluation = next(
        (
            item for item in evaluations
            if item["candidate_id"] == candidate_id
            and item["job_id"] == job_id
        ),
        None
    )

    if not evaluation:
        return {
            "success": False,
            "message": "Candidate evaluation not found."
        }

    prompt = f"""
    You are HireFlow AI's professional recruitment email assistant.

    Write a personalized interview invitation email.

    Candidate: {candidate['name']}
    Job: {job['title']}
    Match Score: {evaluation['match_score']}

    Evaluation Report:
    {evaluation['evaluation_report']}

    Return ONLY valid JSON:
    {{
        "subject": "Interview Invitation",
        "body": "Complete professional email"
    }}
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        email = json.loads(response.text.strip())

        saved = create_email_draft(
            candidate_id=candidate_id,
            subject=email["subject"],
            body=email["body"]
        )

        return {
            "success": True,
            "candidate": candidate["name"],
            "subject": email["subject"],
            "body": email["body"],
            "database_result": saved
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Email Agent error: {str(error)}"
        }
