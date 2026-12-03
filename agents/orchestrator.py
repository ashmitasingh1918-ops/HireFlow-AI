
from agents.resume_agent import run_resume_agent
from agents.evaluation_agent import run_evaluation_agent
from agents.email_agent import run_email_agent


def run_recruitment_workflow(resume_path, job_id):

    print("\n========== H I R E F L O W  A I ==========")

    # STEP 1: Resume Analysis
    print("\n[1/4] Running Resume Agent...")

    resume_result = run_resume_agent(resume_path)

    if not resume_result["success"]:
        return resume_result

    # STEP 2: Identify Candidate
    print("\n[2/4] Identifying Candidate...")

    if "database_result" in resume_result:
        candidate_id = resume_result["database_result"]["candidate_id"]
    else:
        candidate_id = resume_result["candidate_id"]

    print(f"Candidate ID: {candidate_id}")

    # STEP 3: Candidate Evaluation
    print("\n[3/4] Running Evaluation Agent...")

    evaluation_result = run_evaluation_agent(
        candidate_id=candidate_id,
        job_id=job_id
    )

    if not evaluation_result["success"]:
        return evaluation_result

    # STEP 4: Email Draft Generation
    print("\n[4/4] Running Email Agent...")

    email_result = run_email_agent(
        candidate_id=candidate_id,
        job_id=job_id
    )

    if not email_result["success"]:
        return email_result

    return {
        "success": True,
        "candidate_id": candidate_id,
        "resume_analysis": resume_result,
        "evaluation": evaluation_result,
        "email_draft": email_result,
        "message": "Recruitment workflow completed successfully!"
    }
