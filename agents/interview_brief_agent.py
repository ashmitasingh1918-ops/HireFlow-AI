
import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "models/gemini-3.5-flash-lite"


def generate_interview_brief(candidate, job):

    prompt = f"""
    You are an expert recruitment interview assistant.

    Prepare a practical interview brief for the recruiter.

    JOB DETAILS:
    {json.dumps(job, indent=2)}

    CANDIDATE DETAILS:
    {json.dumps(candidate, indent=2)}

    Return ONLY valid JSON with these fields:

    {{
        "candidate_name": "Candidate name",
        "job_title": "Job title",
        "profile_summary": "Short profile summary",
        "strengths": ["strength 1", "strength 2"],
        "skill_gaps": ["gap 1", "gap 2"],
        "interview_questions": [
            {{
                "question": "Interview question",
                "purpose": "What this question evaluates"
            }}
        ],
        "recommendation": "Suggested interview focus"
    }}

    Generate 5 relevant technical and practical interview questions.

    Use only information supported by the supplied candidate
    and job details. Do not invent candidate achievements.
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        content = response.text.strip()

        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0].strip()

        brief = json.loads(content)

        return {
            "success": True,
            "brief": brief
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Interview brief generation failed: {str(error)}"
        }

