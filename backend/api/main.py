from contextlib import asynccontextmanager
import os
from pathlib import Path
import shutil
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")
load_dotenv()

from agents.manager_agent import run_manager_agent
from agents.orchestrator import run_recruitment_workflow
from agents.recruitment_copilot import run_recruitment_copilot
from agents.resume_agent import run_bulk_resume_intake, run_resume_agent
from database.db import initialize_database
from tools.candidate_tools import get_all_candidates, get_candidate_by_id
from tools.job_tools import get_all_jobs, get_job_by_id


def get_allowed_origins():
    """Build CORS origin allowlist while preserving local development defaults."""
    origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    for env_name in ("FRONTEND_URL", "CORS_ORIGINS"):
        raw_value = os.getenv(env_name, "")
        for entry in raw_value.split(","):
            origin = entry.strip().rstrip("/")
            if origin and origin not in origins:
                origins.append(origin)

    return origins


def get_upload_dir():
    """Resolve temporary upload directory inside the backend runtime folder."""
    configured_dir = os.getenv("UPLOAD_DIR", "").strip()
    if not configured_dir:
        return BACKEND_DIR / "uploads"

    path = Path(configured_dir).expanduser()
    if not path.is_absolute():
        path = (BACKEND_DIR / path).resolve()
    return path


def _save_temp_pdf(file: UploadFile) -> Path:
    """Validate an uploaded PDF and persist it temporarily for processing."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    upload_dir = get_upload_dir()
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / f"{uuid.uuid4().hex}.pdf"
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return file_path


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="HireFlow AI",
    description="AI-powered multi-agent recruitment platform",
    version="1.0.0",
    lifespan=lifespan,
)


class ManagerRequest(BaseModel):
    user_request: str


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_origin_regex=os.getenv("CORS_ORIGIN_REGEX") or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# HOME ENDPOINT
@app.get("/")
def home():
    return {
        "success": True,
        "message": "Welcome to HireFlow AI API"
    }


# HEALTH CHECK ENDPOINT
@app.get("/health")
def health_check():
    return {
        "success": True,
        "status": "healthy",
        "service": "HireFlow AI"
    }


# RESUME ANALYSIS ENDPOINT
@app.post("/api/resume/analyze")
async def analyze_resume(file: UploadFile = File(...)):
    file_path = None

    try:
        file_path = _save_temp_pdf(file)

        # Run Resume Analysis Agent
        result = run_resume_agent(str(file_path), original_filename=file.filename)

        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Resume analysis failed: {str(error)}"
        )

    finally:
        # Delete temporary PDF
        if file_path and file_path.exists():
            file_path.unlink()

        await file.close()


@app.post("/api/recruitment/run")
async def run_recruitment(
    file: UploadFile = File(...),
    job_id: int = Form(...)
):
    file_path = None

    try:
        file_path = _save_temp_pdf(file)

        result = run_recruitment_workflow(
            resume_path=str(file_path),
            job_id=job_id
        )

        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Recruitment workflow failed: {str(error)}"
        )

    finally:
        if file_path and file_path.exists():
            file_path.unlink()

        await file.close()


# GET ALL JOBS
@app.get("/api/jobs")
def list_jobs():
    return {
        "success": True,
        "jobs": get_all_jobs()
    }


# GET JOB BY ID
@app.get("/api/jobs/{job_id}")
def job_details(job_id: int):
    job = get_job_by_id(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    return {
        "success": True,
        "job": job
    }


# BULK RESUME INTAKE ENDPOINT (AGENT 1)
@app.post("/api/candidates/bulk-upload")
async def bulk_upload_candidates(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="Please select at least one PDF resume to upload."
        )

    temp_paths = []
    batch_items = []

    try:
        upload_dir = get_upload_dir()
        upload_dir.mkdir(parents=True, exist_ok=True)

        for upload in files:
            filename = upload.filename or "unnamed"
            if not upload.filename or not upload.filename.lower().endswith(".pdf"):
                batch_items.append({
                    "filename": filename,
                    "pre_failed_reason": "Only PDF files are supported.",
                })
                continue

            file_path = upload_dir / f"{uuid.uuid4().hex}.pdf"
            temp_paths.append(file_path)

            with file_path.open("wb") as buffer:
                shutil.copyfileobj(upload.file, buffer)

            if file_path.stat().st_size == 0:
                batch_items.append({
                    "filename": filename,
                    "pre_failed_reason": "Uploaded PDF file is empty.",
                })
                continue

            batch_items.append({
                "file_path": str(file_path),
                "filename": filename,
            })

        return run_bulk_resume_intake(batch_items)

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Bulk resume intake failed: {str(error)}"
        )

    finally:
        for path in temp_paths:
            if path.exists():
                path.unlink()

        for upload in files:
            await upload.close()


# GET ALL CANDIDATES
@app.get("/api/candidates")
def list_candidates():
    return {
        "success": True,
        "candidates": get_all_candidates()
    }


# GET CANDIDATE BY ID
@app.get("/api/candidates/{candidate_id}")
def candidate_details(candidate_id: int):
    candidate = get_candidate_by_id(candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    return {
        "success": True,
        "candidate": candidate
    }

# MANAGER AGENT ENDPOINT
@app.post("/api/manager/request")
def manager_request(request: ManagerRequest):

    if not request.user_request.strip():
        raise HTTPException(
            status_code=400,
            detail="Request cannot be empty."
        )

    try:
        result = run_manager_agent(request.user_request)

        if not result.get("success"):
            raise HTTPException(
                status_code=400,
                detail=result.get("message", "Unable to process request.")
            )

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Manager Agent failed: {str(error)}"
        )
@app.post("/api/copilot/run")
def run_copilot(job_id: int, limit: int = 3):

    if limit < 1 or limit > 10:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 10."
        )

    result = run_recruitment_copilot(
        job_id=job_id,
        limit=limit
    )

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result