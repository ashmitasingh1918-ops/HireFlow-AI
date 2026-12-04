
from tools.candidate_tools import get_all_candidates
from tools.evaluation_tools import get_all_evaluations
from tools.job_tools import get_job_by_id


def normalize_skills(value):
    """Convert stored skills into a normalized set."""
    if not value:
        return set()

    if isinstance(value, list):
        skills = value
    else:
        skills = value.split(",")

    return {
        skill.strip().lower()
        for skill in skills
        if skill.strip()
    }


def rank_candidates_for_job(job_id, limit=3):
    """
    Rank candidates using job skill overlap and
    previously saved AI evaluation scores.
    """

    job = get_job_by_id(job_id)

    if not job:
        return {
            "success": False,
            "message": f"Job with ID {job_id} was not found."
        }

    candidates = get_all_candidates()
    evaluations = get_all_evaluations()

    if not candidates:
        return {
            "success": True,
            "job": job,
            "total_candidates": 0,
            "shortlist": [],
            "message": "No candidates are registered."
        }

    required_skills = normalize_skills(
        job.get("required_skills")
    )

    ranked_candidates = []

    for candidate in candidates:

        candidate_skills = normalize_skills(
            candidate.get("skills")
        )

        matching_skills = sorted(
            required_skills.intersection(candidate_skills)
        )

        missing_skills = sorted(
            required_skills - candidate_skills
        )

        skill_score = (
            len(matching_skills) / len(required_skills) * 100
            if required_skills else 0
        )

        # Find the latest saved evaluation for this job
        candidate_evaluations = [
            evaluation
            for evaluation in evaluations
            if evaluation["candidate_id"] == candidate["id"]
            and evaluation["job_id"] == job_id
        ]

        latest_evaluation = (
            max(candidate_evaluations, key=lambda item: item["id"])
            if candidate_evaluations else None
        )

        evaluation_score = (
            float(latest_evaluation["match_score"])
            if latest_evaluation
            and latest_evaluation.get("match_score") is not None
            else None
        )

        # Prefer actual saved AI evaluations when available.
        if evaluation_score is not None:
            final_score = (
                0.7 * evaluation_score
                + 0.3 * skill_score
            )
            ranking_basis = "Saved AI evaluation + skill overlap"
        else:
            final_score = skill_score
            ranking_basis = "Skill overlap only; no saved evaluation"

        ranked_candidates.append({
            "candidate_id": candidate["id"],
            "name": candidate["name"],
            "email": candidate["email"],
            "skills": candidate.get("skills"),
            "experience": candidate.get("experience"),
            "education": candidate.get("education"),
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "skill_match_score": round(skill_score, 2),
            "evaluation_score": evaluation_score,
            "final_score": round(final_score, 2),
            "ranking_basis": ranking_basis,
            "evaluation_report": (
                latest_evaluation.get("evaluation_report")
                if latest_evaluation else None
            )
        })

    ranked_candidates.sort(
        key=lambda candidate: candidate["final_score"],
        reverse=True
    )

    shortlist = ranked_candidates[:max(1, min(limit, 10))]

    for index, candidate in enumerate(shortlist, start=1):
        candidate["rank"] = index

    return {
        "success": True,
        "job": job,
        "total_candidates": len(candidates),
        "shortlist": shortlist,
        "message": (
            f"Ranked {len(candidates)} candidates "
            f"for {job['title']}."
        )
    }
