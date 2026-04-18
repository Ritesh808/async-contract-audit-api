from typing import Dict, Optional
from app.models.job import AuditJob


class JobStore:
    def __init__(self):
        self.jobs: Dict[str, AuditJob] = {}

    async def create(self, job: AuditJob):
        self.jobs[job.job_id] = job

    async def get(self, job_id: str) -> Optional[AuditJob]:
        return self.jobs.get(job_id)

    async def update(self, job: AuditJob):
        # Ensure job exists before updating
        if job.job_id in self.jobs:
            self.jobs[job.job_id] = job
        else:
            raise ValueError(f"Job {job.job_id} not found")

    async def all_jobs(self):
        return list(self.jobs.values())


job_store = JobStore()