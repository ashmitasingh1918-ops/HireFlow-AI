
from tools.copilot_tools import rank_candidates_for_job
from agents.interview_brief_agent import generate_interview_brief
from agents.copilot_email_agent import generate_copilot_email


def run_recruitment_copilot(job_id, limit=3):

    # Step 1: Search and rank candidates
    ranking = rank_candidates_for_job(job_id, limit)

    if not ranking["success"]:
        return ranking

    job = ranking["job"]
    results = []

    # Step 2: Generate an interview brief and email for each candidate
    for candidate in ranking["shortlist"]:

        brief_result = generate_interview_brief(
            candidate,
            job
        )

        if not brief_result["success"]:
            results.append({
                "candidate": candidate["name"],
                "success": False,
                "stage": "interview_brief",
                "message": brief_result["message"]
            })
            continue

        email_result = generate_copilot_email(
            candidate,
            job,
            brief_result["brief"]
        )

        results.append({
            "success": email_result["success"],
            "candidate": candidate["name"],
            "email": candidate.get("email"),
            "candidate_id": candidate["candidate_id"],
            "rank": candidate["rank"],
            "match_score": candidate["final_score"],
            "ranking_basis": candidate["ranking_basis"],
            "matching_skills": candidate["matching_skills"],
            "missing_skills": candidate["missing_skills"],
            "interview_brief": brief_result["brief"],
            "email_draft": email_result
            
        })

    successful = sum(
        1 for result in results if result["success"]
    )

    return {
        "success": True,
        "job": job,
        "total_candidates_analyzed": ranking["total_candidates"],
        "shortlisted": len(ranking["shortlist"]),
        "completed": successful,
        "results": results,
        "message": (
            f"Recruitment Copilot shortlisted "
            f"{len(ranking['shortlist'])} candidates "
            f"and completed {successful} candidate workflows."
        )
    }
