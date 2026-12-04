
import os

from dotenv import load_dotenv
from google import genai

from tools.email_tools import create_email_draft

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "models/gemini-3.5-flash-lite"


def generate_copilot_email(candidate, job, brief):

    prompt = f"""
    You are a professional recruitment communication assistant.

    Write a personalized interview invitation email.

    JOB:
    {job}

    CANDIDATE:
    {candidate}

    INTERVIEW BRIEF:
    {brief}

    Requirements:
    - Address the candidate by name.
    - Mention the job title.
    - Personalize the message using relevant skills.
    - Invite the candidate to an interview.
    - Do not invent interview dates or times.
    - Keep it professional and concise.

    Return only the email content.
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        body = response.text.strip()

        if not body:
            raise ValueError("Gemini returned an empty email.")

        subject = f"Interview Invitation - {job['title']}"

        saved = create_email_draft(
            candidate_id=candidate["candidate_id"],
            subject=subject,
            body=body
        )

        return {
            "success": True,
            "candidate_id": candidate["candidate_id"],
            "subject": subject,
            "body": body,
            "draft_id": saved["draft_id"],
            "message": "Personalized interview email saved successfully."
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Email generation failed: {str(error)}"
        }
