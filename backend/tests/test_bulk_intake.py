import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import agents.resume_agent as resume_agent
from api.main import app
from database.db import initialize_database
from tests.test_database_and_tools import _build_minimal_pdf
from tools.candidate_tools import create_candidate, get_all_candidates
from tools.email_tools import get_all_email_drafts
from tools.evaluation_tools import get_all_evaluations


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "bulk_intake_test.db"
    upload_dir = tmp_path / "uploads"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    monkeypatch.setenv("UPLOAD_DIR", str(upload_dir))
    initialize_database()
    return {"db": db_file, "uploads": upload_dir}


def _mock_gemini_by_resume_text(mapping):
    def generate_content(*, model, contents):
        for key, payload in mapping.items():
            if key in contents:
                return SimpleNamespace(text=json.dumps(payload))
        return SimpleNamespace(text=json.dumps({}))

    return SimpleNamespace(
        models=SimpleNamespace(generate_content=generate_content)
    )


def test_bulk_upload_registers_multiple_valid_pdfs_without_evaluation(isolated_env, monkeypatch):
    monkeypatch.setattr(
        resume_agent,
        "get_gemini_client",
        lambda: _mock_gemini_by_resume_text(
            {
                "Alice Johnson": {
                    "name": "Alice Johnson",
                    "email": "Alice.Johnson@Example.com",
                    "phone": "+91-9811111111",
                    "skills": ["Python", "FastAPI", "SQL"],
                    "education": "B.Tech CSE, 2024",
                    "experience": "Backend Intern at Acme (6 months)",
                    "qualifications": "AWS Certified Cloud Practitioner",
                },
                "Rohan Verma": {
                    "name": "Rohan Verma",
                    "email": "rohan.verma@example.com",
                    "phone": "+91-9822222222",
                    "skills": ["React", "TypeScript", "CSS"],
                    "education": "BCA, 2025",
                    "experience": "Frontend Intern at WebCorp",
                    "qualifications": "Full Stack Bootcamp Graduate",
                },
            }
        ),
    )

    pdf_alice = _build_minimal_pdf("Alice Johnson Alice.Johnson@Example.com Python FastAPI SQL")
    pdf_rohan = _build_minimal_pdf("Rohan Verma rohan.verma@example.com React TypeScript")

    with TestClient(app) as client:
        response = client.post(
            "/api/candidates/bulk-upload",
            files=[
                ("files", ("alice_resume.pdf", pdf_alice, "application/pdf")),
                ("files", ("rohan_resume.pdf", pdf_rohan, "application/pdf")),
            ],
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["summary"] == {
            "total_uploaded": 2,
            "registered_count": 2,
            "duplicate_count": 0,
            "failed_count": 0,
        }
        assert len(data["registered_candidates"]) == 2
        assert data["registered_candidates"][0]["email"] == "alice.johnson@example.com"
        assert data["registered_candidates"][0]["qualifications"] == "AWS Certified Cloud Practitioner"

        # Candidates are retrievable via GET /api/candidates
        list_resp = client.get("/api/candidates")
        assert list_resp.status_code == 200
        assert len(list_resp.json()["candidates"]) == 2

    # Agent 1 must NOT perform evaluations or email drafts
    assert len(get_all_evaluations()) == 0
    assert len(get_all_email_drafts()) == 0
    # Temp upload directory must be empty
    assert list(isolated_env["uploads"].glob("*")) == []


def test_bulk_upload_skips_case_insensitive_and_in_batch_duplicates(isolated_env, monkeypatch):
    create_candidate(
        name="Existing Alice",
        email="Alice@Example.com",
        skills="Python, SQL",
        experience="1 year",
    )

    monkeypatch.setattr(
        resume_agent,
        "get_gemini_client",
        lambda: _mock_gemini_by_resume_text(
            {
                "Alice Duplicate": {
                    "name": "Alice Duplicate",
                    "email": "alice@example.com",
                    "phone": "111",
                    "skills": ["Python"],
                    "education": "B.Tech",
                    "experience": "1 year",
                    "qualifications": "B.Tech",
                },
                "Bob First": {
                    "name": "Bob First",
                    "email": "Bob.Smith@Example.com",
                    "phone": "222",
                    "skills": ["Go", "Docker"],
                    "education": "B.E.",
                    "experience": "2 years",
                    "qualifications": "CKA",
                },
                "Bob Second": {
                    "name": "Bob Second",
                    "email": "bob.smith@example.com",
                    "phone": "222",
                    "skills": ["Go", "Docker"],
                    "education": "B.E.",
                    "experience": "2 years",
                    "qualifications": "CKA",
                },
            }
        ),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/candidates/bulk-upload",
            files=[
                ("files", ("alice_dup.pdf", _build_minimal_pdf("Alice Duplicate"), "application/pdf")),
                ("files", ("bob_1.pdf", _build_minimal_pdf("Bob First"), "application/pdf")),
                ("files", ("bob_2.pdf", _build_minimal_pdf("Bob Second"), "application/pdf")),
            ],
        )

    assert response.status_code == 200
    data = response.json()
    assert data["summary"] == {
        "total_uploaded": 3,
        "registered_count": 1,
        "duplicate_count": 2,
        "failed_count": 0,
    }
    assert data["registered_candidates"][0]["email"] == "bob.smith@example.com"
    assert len(data["duplicates"]) == 2
    assert len(get_all_candidates()) == 2


def test_bulk_upload_handles_invalid_empty_and_incomplete_resumes_in_batch(isolated_env, monkeypatch):
    monkeypatch.setattr(
        resume_agent,
        "get_gemini_client",
        lambda: _mock_gemini_by_resume_text(
            {
                "Valid Candidate": {
                    "name": "Valid Candidate",
                    "email": "valid@example.com",
                    "phone": "9999999999",
                    "skills": ["Python", "SQL"],
                    "education": "B.Tech",
                    "experience": "1 year",
                    "qualifications": "B.Tech CS",
                },
                "Incomplete Resume": {
                    "name": "Incomplete Person",
                    "email": None,
                    "phone": None,
                    "skills": [],
                    "education": None,
                    "experience": None,
                    "qualifications": None,
                },
            }
        ),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/candidates/bulk-upload",
            files=[
                ("files", ("notes.txt", b"not a pdf", "text/plain")),
                ("files", ("empty.pdf", b"", "application/pdf")),
                ("files", ("corrupt.pdf", b"corrupted bytes", "application/pdf")),
                ("files", ("incomplete.pdf", _build_minimal_pdf("Incomplete Resume"), "application/pdf")),
                ("files", ("valid.pdf", _build_minimal_pdf("Valid Candidate"), "application/pdf")),
            ],
        )

    assert response.status_code == 200
    data = response.json()
    assert data["summary"] == {
        "total_uploaded": 5,
        "registered_count": 1,
        "duplicate_count": 0,
        "failed_count": 4,
    }
    failed_names = {item["filename"] for item in data["failed"]}
    assert failed_names == {"notes.txt", "empty.pdf", "corrupt.pdf", "incomplete.pdf"}
    assert data["registered_candidates"][0]["name"] == "Valid Candidate"
    assert list(isolated_env["uploads"].glob("*")) == []


def test_bulk_upload_requires_files(isolated_env):
    with TestClient(app) as client:
        response = client.post("/api/candidates/bulk-upload")

    assert response.status_code == 422


def test_agent2_copilot_ranks_candidates_registered_by_bulk_intake(isolated_env, monkeypatch):
    import agents.copilot_email_agent as copilot_email_agent
    import agents.interview_brief_agent as interview_brief_agent
    from tools.job_tools import create_job

    monkeypatch.setattr(
        resume_agent,
        "get_gemini_client",
        lambda: _mock_gemini_by_resume_text(
            {
                "Alice Backend": {
                    "name": "Alice Backend",
                    "email": "alice.backend@example.com",
                    "phone": "111",
                    "skills": ["Python", "FastAPI", "SQL"],
                    "education": "B.Tech CS",
                    "experience": "1 year backend",
                    "qualifications": "B.Tech CS",
                },
                "Bob Frontend": {
                    "name": "Bob Frontend",
                    "email": "bob.frontend@example.com",
                    "phone": "222",
                    "skills": ["React", "CSS"],
                    "education": "BCA",
                    "experience": "1 year frontend",
                    "qualifications": "BCA",
                },
            }
        ),
    )
    monkeypatch.setattr(
        interview_brief_agent,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: SimpleNamespace(
                    text=json.dumps(
                        {
                            "candidate_name": "Candidate",
                            "job_title": "Python API Engineer",
                            "profile_summary": "Summary",
                            "strengths": ["Python"],
                            "skill_gaps": [],
                            "interview_questions": [
                                {"question": "How does FastAPI validate input?", "purpose": "API design"}
                            ],
                            "recommendation": "Interview",
                        }
                    )
                )
            )
        ),
    )
    monkeypatch.setattr(
        copilot_email_agent,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: SimpleNamespace(
                    text="Dear Candidate, please join us for an interview."
                )
            )
        ),
    )

    job = create_job(
        title="Python API Engineer",
        department="Engineering",
        experience_level="Entry",
        required_skills="Python, FastAPI, SQL",
        job_description="Build FastAPI APIs.",
    )

    with TestClient(app) as client:
        intake_resp = client.post(
            "/api/candidates/bulk-upload",
            files=[
                ("files", ("alice.pdf", _build_minimal_pdf("Alice Backend"), "application/pdf")),
                ("files", ("bob.pdf", _build_minimal_pdf("Bob Frontend"), "application/pdf")),
            ],
        )
        assert intake_resp.status_code == 200
        assert intake_resp.json()["summary"]["registered_count"] == 2

        copilot_resp = client.post(f"/api/copilot/run?job_id={job['job_id']}&limit=2")
        assert copilot_resp.status_code == 200
        cop = copilot_resp.json()
        assert cop["success"] is True
        assert cop["shortlisted"] == 2
        assert cop["completed"] == 2
        assert cop["results"][0]["candidate"] == "Alice Backend"
        assert cop["results"][0]["rank"] == 1
        assert len(get_all_email_drafts()) == 2


def test_bulk_intake_classifies_domain_level_and_completeness(isolated_env, monkeypatch):
    assert resume_agent.normalize_primary_domain("Backend Development") == "Backend Development"
    assert resume_agent.normalize_primary_domain("ai/ml") == "Artificial Intelligence / Machine Learning"
    assert resume_agent.normalize_primary_domain(None) == "Unknown"
    assert resume_agent.normalize_experience_level("Fresher") == "Fresher"
    assert resume_agent.normalize_experience_level("uncertain") == "Unknown"

    monkeypatch.setattr(
        resume_agent,
        "get_gemini_client",
        lambda: _mock_gemini_by_resume_text(
            {
                "Full Profile": {
                    "name": "Priya Nair",
                    "email": "priya.nair@example.com",
                    "phone": "+91-9800000000",
                    "skills": ["Python", "PyTorch", "SQL"],
                    "education": "M.Tech AI, IISc",
                    "experience": "2 years ML Engineer",
                    "qualifications": "M.Tech AI",
                    "projects": ["Vision Classifier"],
                    "certifications": ["TensorFlow Developer"],
                    "primary_domain": "Artificial Intelligence / Machine Learning",
                    "experience_level": "Experienced",
                },
                "Partial Unknowns": {
                    "name": "Karan Mehta",
                    "email": "karan@example.com",
                    "phone": None,
                    "skills": ["JavaScript", "HTML"],
                    "education": "B.Sc CS",
                    "experience": None,
                    "qualifications": None,
                    "projects": None,
                    "certifications": None,
                    "primary_domain": None,
                    "experience_level": None,
                },
            }
        ),
    )

    with TestClient(app) as client:
        resp = client.post(
            "/api/candidates/bulk-upload",
            files=[
                ("files", ("full.pdf", _build_minimal_pdf("Full Profile"), "application/pdf")),
                ("files", ("partial.pdf", _build_minimal_pdf("Partial Unknowns"), "application/pdf")),
            ],
        )

        assert resp.status_code == 200
        registered = resp.json()["registered_candidates"]
        assert len(registered) == 2

        full_item = next(c for c in registered if c["name"] == "Priya Nair")
        assert full_item["primary_domain"] == "Artificial Intelligence / Machine Learning"
        assert full_item["experience_level"] == "Experienced"
        assert full_item["profile_completeness"] == 100

        partial_item = next(c for c in registered if c["name"] == "Karan Mehta")
        assert partial_item["primary_domain"] == "Unknown"
        assert partial_item["experience_level"] == "Unknown"
        assert partial_item["profile_completeness"] == 44  # 4 of 9 fields

        listed = client.get("/api/candidates").json()["candidates"]
        stored_full = next(c for c in listed if c["email"] == "priya.nair@example.com")
        assert stored_full["primary_domain"] == "Artificial Intelligence / Machine Learning"
        assert stored_full["experience_level"] == "Experienced"
        assert stored_full["profile_completeness"] == 100
