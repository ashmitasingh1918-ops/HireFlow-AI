from fastapi import Form
from agents.orchestrator import run_recruitment_workflow
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid

from agents.resume_agent import run_resume_agent

app = FastAPI(
    title="HireFlow AI",
    description="AI-powered multi-agent recruitment platform",
    version="1.0.0"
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

