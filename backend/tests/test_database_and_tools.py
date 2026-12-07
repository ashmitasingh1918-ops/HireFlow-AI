import pytest

from database.db import initialize_database, get_connection
from tools.candidate_tools import (
    create_candidate,
    get_all_candidates,
    get_candidate_by_email,
    get_candidate_by_id,
    update_candidate_by_email,
)
from tools.copilot_tools import normalize_skills, rank_candidates_for_job
from tools.email_tools import (
    create_email_draft,
    get_all_email_drafts,
    get_candidate_email_drafts,
    get_email_draft_by_id,
)
from tools.evaluation_tools import create_evaluation
from tools.job_tools import create_job, get_all_jobs, get_job_by_id
from utils.resume_parser import extract_resume_text


def _build_minimal_pdf(text: str) -> bytes:
    """Create a valid single-page PDF containing the supplied ASCII text."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT\n/F1 12 Tf\n72 720 Td\n({escaped}) Tj\nET\n".encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
        ),
        (
            f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1")
            + stream
            + b"endstream\nendobj\n"
        ),
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    header = b"%PDF-1.4\n"
    offsets = []
    body = bytearray(header)
    for obj in objects:
        offsets.append(len(body))
        body.extend(obj)

    xref_pos = len(body)
    body.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    body.extend(b"0000000000 65535 f \n")
    for offset in offsets:
        body.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))

    body.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    return bytes(body)


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test_hireflow.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    initialize_database()
    return db_file


def test_initialize_database_creates_expected_tables_and_columns(isolated_db):
    connection = get_connection()
    try:
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        assert {"jobs", "candidates", "evaluations", "email_drafts"}.issubset(tables)

        candidate_cols = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(candidates)").fetchall()
        }
        assert {
            "phone",
            "education",
            "projects",
            "certifications",
            "qualifications",
            "primary_domain",
            "experience_level",
            "profile_completeness",
        }.issubset(candidate_cols)
    finally:
        connection.close()


def test_job_tools_crud(isolated_db):
    created = create_job(
        title="Backend Python Intern",
        department="Engineering",
        experience_level="Fresher",
        required_skills="Python, FastAPI, SQL",
        job_description="Build backend APIs.",
    )
    assert created["success"] is True
    job_id = created["job_id"]

    jobs = get_all_jobs()
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Backend Python Intern"

    fetched = get_job_by_id(job_id)
    assert fetched["department"] == "Engineering"
    assert get_job_by_id(999999) is None


def test_candidate_tools_crud_and_update_by_email(isolated_db):
    created = create_candidate(
        name="Rahul Sharma",
        email="rahul@example.com",
        skills=["Python", "SQL", "REST APIs"],
        experience="Fresher",
        resume_filename="rahul_resume.pdf",
    )
    assert created["success"] is True
    candidate_id = created["candidate_id"]

    all_candidates = get_all_candidates()
    assert len(all_candidates) == 1
    assert all_candidates[0]["skills"] == "Python, SQL, REST APIs"

    by_id = get_candidate_by_id(candidate_id)
    by_email = get_candidate_by_email("rahul@example.com")
    by_email_upper = get_candidate_by_email("  RAHUL@EXAMPLE.COM ")
    assert by_id["email"] == "rahul@example.com"
    assert by_email["id"] == candidate_id
    assert by_email_upper["id"] == candidate_id

    updated = update_candidate_by_email(
        email="rahul@example.com",
        name="Rahul K. Sharma",
        skills="Python, FastAPI, SQL",
        experience="1 year",
        resume_filename="rahul_v2.pdf",
        phone="9999999999",
    )
    assert updated["success"] is True
    refreshed = get_candidate_by_id(candidate_id)
    assert refreshed["name"] == "Rahul K. Sharma"
    assert refreshed["phone"] == "9999999999"


def test_email_tools_crud(isolated_db):
    cand = create_candidate(
        name="Ananya Sharma",
        email="ananya@example.com",
        skills="Python, SQL",
        experience="Fresher",
    )
    cid = cand["candidate_id"]

    draft = create_email_draft(
        candidate_id=cid,
        subject="Interview Invitation - HireFlow AI",
        body="Dear Ananya, please join us for an interview.",
    )
    assert draft["success"] is True
    draft_id = draft["draft_id"]

    assert len(get_all_email_drafts()) == 1
    assert get_email_draft_by_id(draft_id)["subject"] == "Interview Invitation - HireFlow AI"
    assert len(get_candidate_email_drafts(cid)) == 1


def test_copilot_ranking_uses_skill_overlap_and_evaluations(isolated_db):
    assert normalize_skills("Python, SQL , FastAPI") == {"python", "sql", "fastapi"}

    job = create_job(
        title="Python Engineer",
        department="Engineering",
        experience_level="Entry",
        required_skills="Python, FastAPI, SQL",
        job_description="API services",
    )
    job_id = job["job_id"]

    c1 = create_candidate("Alice", "alice@example.com", "Python, FastAPI, SQL", "2 years")
    c2 = create_candidate("Bob", "bob@example.com", "Python", "1 year")
    create_evaluation(c1["candidate_id"], job_id, 92.0, "Strong match")

    ranking = rank_candidates_for_job(job_id, limit=2)
    assert ranking["success"] is True
    assert ranking["total_candidates"] == 2
    assert len(ranking["shortlist"]) == 2
    assert ranking["shortlist"][0]["name"] == "Alice"
    assert ranking["shortlist"][0]["rank"] == 1
    assert ranking["shortlist"][0]["ranking_basis"] == "Saved AI evaluation + skill overlap"
    assert ranking["shortlist"][1]["name"] == "Bob"


def test_resume_parser_extracts_valid_pdf_and_rejects_invalid_inputs(tmp_path):
    pdf_path = tmp_path / "sample_resume.pdf"
    pdf_path.write_bytes(_build_minimal_pdf("Priya Verma Python FastAPI SQL"))

    extracted = extract_resume_text(str(pdf_path))
    assert extracted["success"] is True
    assert "Priya Verma" in extracted["text"]

    missing = extract_resume_text(str(tmp_path / "missing.pdf"))
    assert missing["success"] is False

    txt_path = tmp_path / "not_a_pdf.txt"
    txt_path.write_text("plain text", encoding="utf-8")
    non_pdf = extract_resume_text(str(txt_path))
    assert non_pdf["success"] is False
