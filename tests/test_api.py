
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["success"] is True


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_get_all_candidates():
    response = client.get("/api/candidates")

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert isinstance(response.json()["candidates"], list)


def test_get_all_jobs():
    response = client.get("/api/jobs")

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert isinstance(response.json()["jobs"], list)


def test_candidate_not_found():
    response = client.get("/api/candidates/999999")

    assert response.status_code == 404


def test_job_not_found():
    response = client.get("/api/jobs/999999")

    assert response.status_code == 404

def test_resume_upload_rejects_non_pdf():
    response = client.post(
        "/api/resume/analyze",
        files={
            "file": (
                "resume.txt",
                b"This is not a PDF",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert "Only PDF files are supported." in response.json()["detail"]


def test_resume_upload_rejects_missing_file():
    response = client.post("/api/resume/analyze")

    assert response.status_code == 422
