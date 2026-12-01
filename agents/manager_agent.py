
from agents.job_agent import run_job_agent
from agents.candidate_agent import run_candidate_agent


def run_manager_agent(user_request):

    request = user_request.lower()

    job_keywords = [
        "create a job",
        "add a job",
        "job posting",
        "job vacancy",
        "recruitment opening",
        "new job",
        "create job"
    ]

    candidate_keywords = [
        "register a candidate",
        "register new candidate",
        "register a new candidate",
        "add a candidate",
        "add new candidate",
        "candidate profile",
        "candidate details",
        "onboard a candidate",
        "new applicant",
        "register applicant"
    ]

    if any(keyword in request for keyword in job_keywords):

        print("Manager Agent: Delegating to Job Agent...")
        return run_job_agent(user_request)

    elif any(keyword in request for keyword in candidate_keywords):

        print("Manager Agent: Delegating to Candidate Agent...")
        return run_candidate_agent(user_request)

    else:

        return {
            "success": False,
            "message": "I could not identify the requested action."
        }
