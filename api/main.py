from fastapi import Form
from agents.orchestrator import run_recruitment_workflow
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid
from agents.recruitment_copilot import run_recruitment_copilot
from tools.job_tools import get_all_jobs, get_job_by_id
from tools.candidate_tools import get_all_candidates, get_candidate_by_id
from fastapi.middleware.cors import CORSMiddleware
from agents.resume_agent import run_resume_agent
from agents.manager_agent import run_manager_agent
from pydantic import BaseModel

app = FastAPI(
    title="HireFlow AI",
    description="AI-powered multi-agent recruitment platform",
    version="1.0.0"
)
class ManagerRequest(BaseModel):
    user_request: str
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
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

    # Validate file
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)

    file_path = upload_dir / f"{uuid.uuid4().hex}.pdf"

    try:
        # Save uploaded PDF temporarily
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Run Resume Analysis Agent
        result = run_resume_agent(str(file_path))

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
        if file_path.exists():
            file_path.unlink()

        await file.close()


@app.post("/api/recruitment/run")
async def run_recruitment(
    file: UploadFile = File(...),
    job_id: int = Form(...)
):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)

    file_path = upload_dir / f"{uuid.uuid4().hex}.pdf"

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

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
        if file_path.exists():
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