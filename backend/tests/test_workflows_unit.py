import json
from types import SimpleNamespace

import pytest

import agents.candidate_agent as candidate_agent
import agents.copilot_email_agent as copilot_email_agent
import agents.email_agent as email_agent
import agents.evaluation_agent as evaluation_agent
import agents.interview_brief_agent as interview_brief_agent
import agents.job_agent as job_agent
import agents.manager_agent as manager_agent
import agents.resume_agent as resume_agent
from agents.orchestrator import run_recruitment_workflow
from agents.recruitment_copilot import run_recruitment_copilot
from database.db import initialize_database
from tests.test_database_and_tools import _build_minimal_pdf
from tools.candidate_tools import create_candidate, get_all_candidates
from tools.email_tools import get_all_email_drafts
from tools.evaluation_tools import get_all_evaluations
from tools.job_tools import create_job, get_all_jobs


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    db_file = tmp_path / "workflow_test.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    initialize_database()
    return db_file


def _mock_gemini_response(payload):
    text = payload if isinstance(payload, str) else json.dumps(payload)
    return SimpleNamespace(text=text)


def test_manager_agent_routes_job_and_candidate_requests(monkeypatch):
    monkeypatch.setattr(
        manager_agent,
        "run_job_agent",
        lambda req: {"success": True, "routed_to": "job_agent", "req": req},
    )
    monkeypatch.setattr(
        manager_agent,
        "run_candidate_agent",
        lambda req: {"success": True, "routed_to": "candidate_agent", "req": req},
    )

    job_res = manager_agent.run_manager_agent(
        "Create a Python Developer job in Engineering requiring Python and SQL."
    )
    assert job_res["success"] is True
    assert job_res["routed_to"] == "job_agent"

    cand_res = manager_agent.run_manager_agent(
        "Register a new candidate named Ananya Sharma with Python and React."
    )
    assert cand_res["success"] is True
    assert cand_res["routed_to"] == "candidate_agent"

    unclear_res = manager_agent.run_manager_agent("Hello, what is the weather?")
    assert unclear_res["success"] is False


def test_job_agent_persists_job(isolated_db, monkeypatch):
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: _mock_gemini_response(
                {
                    "title": "Python Developer Intern",
                    "department": "Engineering",
                    "experience_level": "Fresher",
                    "required_skills": ["Python", "SQL", "REST APIs"],
                    "job_description": "Assist backend team with FastAPI services.",
                }
            )
        )
    )
    monkeypatch.setattr(job_agent, "get_gemini_client", lambda: fake_client)

    result = job_agent.run_job_agent("Create a Python Developer Intern position.")
    assert result["success"] is True

    jobs = get_all_jobs()
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Python Developer Intern"
    assert jobs[0]["required_skills"] == "Python, SQL, REST APIs"


def test_candidate_agent_persists_candidate(isolated_db, monkeypatch):
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: _mock_gemini_response(
                {
                    "name": "Priya Verma",
                    "email": "priya@example.com",
                    "skills": ["Python", "SQL", "REST APIs"],
                    "experience": "Fresher",
                    "resume_filename": "priya_resume.pdf",
                }
            )
        )
    )
    monkeypatch.setattr(candidate_agent, "get_gemini_client", lambda: fake_client)

    result = candidate_agent.run_candidate_agent("Register Priya Verma...")
    assert result["success"] is True

    candidates = get_all_candidates()
    assert len(candidates) == 1
    assert candidates[0]["email"] == "priya@example.com"


def test_full_recruitment_workflow_with_mocked_gemini(isolated_db, tmp_path, monkeypatch):
    job = create_job(
        title="Backend Developer",
        department="Engineering",
        experience_level="Entry",
        required_skills="Python, FastAPI, SQL",
        job_description="Develop APIs.",
    )
    job_id = job["job_id"]

    pdf_path = tmp_path / "candidate_resume.pdf"
    pdf_path.write_bytes(_build_minimal_pdf("Aarav Mehta aarav@example.com Python FastAPI SQL"))

    monkeypatch.setattr(
        resume_agent,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: _mock_gemini_response(
                    {
                        "name": "Aarav Mehta",
                        "email": "aarav@example.com",
                        "phone": "9876543210",
                        "skills": ["Python", "FastAPI", "SQL"],
                        "experience": "1 year backend internship",
                        "education": "B.Tech CSE",
                        "projects": ["API Gateway"],
                        "certifications": [],
                        "resume_filename": "candidate_resume.pdf",
                    }
                )
            )
        ),
    )
    monkeypatch.setattr(
        evaluation_agent,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: _mock_gemini_response(
                    {
                        "match_score": 88,
                        "strengths": ["Python", "FastAPI", "SQL"],
                        "missing_skills": [],
                        "areas_for_improvement": ["System design"],
                        "recommendation": "Strong shortlist",
                    }
                )
            )
        ),
    )
    monkeypatch.setattr(
        email_agent,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: _mock_gemini_response(
                    {
                        "subject": "Interview Invitation - Backend Developer",
                        "body": "Dear Aarav, we would like to invite you to an interview.",
                    }
                )
            )
        ),
    )

    result = run_recruitment_workflow(str(pdf_path), job_id)
    assert result["success"] is True
    assert result["evaluation"]["match_score"] == 88.0
    assert len(get_all_candidates()) == 1
    assert len(get_all_evaluations()) == 1
    assert len(get_all_email_drafts()) == 1


def test_recruitment_copilot_workflow_with_mocked_gemini(isolated_db, monkeypatch):
    job = create_job(
        title="Full Stack Intern",
        department="Engineering",
        experience_level="Fresher",
        required_skills="Python, React, SQL",
        job_description="Full stack web dev.",
    )
    job_id = job["job_id"]
    create_candidate("Neha Singh", "neha@example.com", "Python, React, SQL", "Internship")
    create_candidate("Kabir Rao", "kabir@example.com", "Python", "Fresher")

    monkeypatch.setattr(
        interview_brief_agent,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: _mock_gemini_response(
                    {
                        "candidate_name": "Candidate",
                        "job_title": "Full Stack Intern",
                        "profile_summary": "Matches core stack.",
                        "strengths": ["Python"],
                        "skill_gaps": [],
                        "interview_questions": [
                            {"question": "Explain REST APIs.", "purpose": "API fundamentals"}
                        ],
                        "recommendation": "Proceed with technical round.",
                    }
                )
            )
        ),
    )
    monkeypatch.setattr(
        copilot_email_agent,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: _mock_gemini_response(
                    "Dear Candidate, we invite you to interview for Full Stack Intern."
                )
            )
        ),
    )

    result = run_recruitment_copilot(job_id=job_id, limit=2)
    assert result["success"] is True
    assert result["shortlisted"] == 2
    assert result["completed"] == 2
    assert result["results"][0]["candidate"] == "Neha Singh"
    assert len(result["results"][0]["interview_brief"]["interview_questions"]) == 1
    assert len(get_all_email_drafts()) == 2
