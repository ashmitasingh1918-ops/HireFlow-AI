
import re

from agents.job_agent import run_job_agent
from agents.candidate_agent import run_candidate_agent


def run_manager_agent(user_request):

    request = user_request.lower().strip()

    job_pattern = (
        r"\b(?:create|add|post|publish|open)\b"
        r"(?:\s+\w+){0,6}\s+"
        r"\b(?:job|position|vacancy|opening|role)\b"
    )

    candidate_pattern = (
        r"\b(?:register|add|create|onboard)\b"
        r"(?:\s+\w+){0,4}\s+"
        r"\b(?:candidate|applicant)\b"
    )

    job_match = re.search(job_pattern, request)
    candidate_match = re.search(candidate_pattern, request)

    if job_match and candidate_match:
        # Select the intent whose target appears first.
        if job_match.end() < candidate_match.end():
            job_match = job_match
            candidate_match = None
        else:
            candidate_match = candidate_match
            job_match = None

    if job_match:
        print("Manager Agent: Delegating to Job Agent...")
        return run_job_agent(user_request)

    if candidate_match:
        print("Manager Agent: Delegating to Candidate Agent...")
        return run_candidate_agent(user_request)

    return {
        "success": False,
        "message": "Please specify whether you want to create a job or register a candidate."
    }
