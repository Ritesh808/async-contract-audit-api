from app.core.store import job_store
from app.models.job import AuditReport
from app.services.audit_pipeline import run_audit


async def run_job(job_id: str, file_bytes: bytes, text: str, filename: str):
    job = await job_store.get(job_id)

    if not job:
        return

    print(f"[JOB STARTED] {job_id}")

    try:
        # ---------------------------------------
        # 1️⃣ Mark job as running
        # ---------------------------------------
        job.mark_running()
        await job_store.update(job)

        # ---------------------------------------
        # 2️⃣ Run audit pipeline
        # ---------------------------------------
        result = await run_audit(file_bytes, text, filename)

        # ---------------------------------------
        # 3️⃣ Convert to Pydantic model (SAFE)
        # ---------------------------------------
        report = AuditReport(**result)

        # ---------------------------------------
        # 4️⃣ Mark job completed
        # ---------------------------------------
        job.mark_completed(report)

        print(f"[JOB COMPLETED] {job_id}")

    except Exception as e:
        # ---------------------------------------
        # 5️⃣ Handle failure gracefully
        # ---------------------------------------
        job.mark_failed(str(e))
        print(f"[JOB FAILED] {job_id} | ERROR: {e}")

    # ---------------------------------------
    # 6️⃣ Save final state
    # ---------------------------------------
    await job_store.update(job)