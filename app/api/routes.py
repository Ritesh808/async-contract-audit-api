from fastapi import APIRouter, BackgroundTasks, UploadFile, File, Form, HTTPException
from typing import Optional

from app.models.job import AuditJob
from app.core.store import job_store
from app.services.job_runner import run_job

router = APIRouter()


# ------------------------------------------------------------
# 1️⃣ POST — Submit a document for audit
# ------------------------------------------------------------
@router.post("/audit-document")
async def audit_document(
    background_tasks: BackgroundTasks,
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
):
    # Validate input
    if not file and not text:
        raise HTTPException(
            status_code=400,
            detail="Please upload a file or provide text input"
        )

    file_bytes = None
    doc_name = "TEXT_INPUT"

    # Handle file upload
    if file:
        # Optional: basic validation (you can expand later)
        if file.content_type not in ["text/plain", "application/pdf"]:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type"
            )

        file_bytes = await file.read()
        doc_name = file.filename

    # Create job
    job = AuditJob(document=doc_name)
    await job_store.create(job)

    # Run background processing
    background_tasks.add_task(
        run_job,
        job.job_id,
        file_bytes,
        text,
        doc_name
    )

    return {
        "job_id": job.job_id,
        "status": job.status
    }


# ------------------------------------------------------------
# 2️⃣ GET — Check job status
# ------------------------------------------------------------
@router.get("/audit-status/{job_id}")
async def audit_status(job_id: str):

    job = await job_store.get(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return {
        "job_id": job.job_id,
        "status": job.status,
        "document": job.document,
        "report": job.report,
        "error": job.error
    }