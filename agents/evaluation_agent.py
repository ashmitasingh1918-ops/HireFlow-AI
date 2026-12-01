
import json
import os

from google import genai
from dotenv import load_dotenv

from tools.candidate_tools import get_candidate_by_id
from tools.job_tools import get_job_by_id
from tools.evaluation_tools import create_evaluation

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "models/gemini-3.5-flash-lite"


def run_evaluation_agent(candidate_id, job_id):

    candidate = get_candidate_by_id(candidate_id)
    job = get_job_by_id(job_id)

    if not candidate:
        return {
            "success": False,
            "message": "Candidate not found."
        }

    if not job:
        return {
            "success": False,
            "message": "Job not found."
        }

    prompt = f"""
    You are HireFlow AI's Candidate Evaluation Agent.

    Evaluate the candidate against the job requirements.

    CANDIDATE:
    Name: {candidate['name']}
    Skills: {candidate['skills']}
    Experience: {candidate['experience']}

    JOB:
    Title: {job['title']}
    Required Skills: {job['required_skills']}
    Description: {job['job_description']}

    Evaluate:
    1. Skill match
    2. Relevant experience
    3. Missing skills
    4. Strengths
    5. Areas for improvement

    Give a fair match score between 0 and 100.
    Base the score only on the supplied information.
    Do not invent qualifications or experience.

    Return ONLY valid JSON in this format:

    {{
        "match_score": 75,
        "strengths": [],
        "missing_skills": [],
        "areas_for_improvement": [],
        "recommendation": "Short recommendation"
    }}
    """

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        result = json.loads(response.text.strip())

        score = float(result["match_score"])

        if not 0 <= score <= 100:
            raise ValueError("Invalid match score.")

        report = json.dumps(result, indent=4)

        saved = create_evaluation(
            candidate_id=candidate_id,
            job_id=job_id,
            match_score=score,
            evaluation_report=report
        )

        return {
            "success": True,
            "candidate": candidate["name"],
            "job": job["title"],
            "match_score": score,
            "evaluation": result,
            "database_result": saved
        }

    except Exception as error:

        return {
            "success": False,
            "message": f"Evaluation Agent error: {str(error)}"
        }
