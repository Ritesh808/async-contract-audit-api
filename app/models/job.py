from pydantic import BaseModel, Field
from enum import Enum
from typing import List, Optional
from datetime import datetime
import uuid
import pytz


# -----------------------------------------
# Helpers
# -----------------------------------------

IST = pytz.timezone("Asia/Kolkata")


def now_ist():
    """Return timezone-aware IST time."""
    return datetime.now(IST)


def generate_job_id():
    """
    Example: JOB-20260415-225305-A1B2C3
    """
    ts = now_ist().strftime("%Y%m%d-%H%M%S")
    uid = uuid.uuid4().hex[:6].upper()
    return f"JOB-{ts}-{uid}"


# -----------------------------------------
# Enums & Submodels
# -----------------------------------------

class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class PolicyResult(BaseModel):
    policy_name: str
    status: str  # pass / fail / warning
    issue: Optional[str] = None


class AuditReport(BaseModel):
    summary: str
    overall_status: str  # compliant / partially_compliant / non_compliant
    policies: List[PolicyResult]


# -----------------------------------------
# Main Job Model
# -----------------------------------------

class AuditJob(BaseModel):
    job_id: str = Field(default_factory=generate_job_id)
    status: JobStatus = JobStatus.PENDING

    document: Optional[str] = None
    report: Optional[AuditReport] = None
    error: Optional[str] = None

    created_at: datetime = Field(default_factory=now_ist)
    updated_at: datetime = Field(default_factory=now_ist)
    duration_seconds: Optional[float] = None

    # -----------------------------------------
    # Helper methods (optional but useful)
    # -----------------------------------------

    def mark_running(self):
        self.status = JobStatus.RUNNING
        self.updated_at = now_ist()

    def mark_completed(self, report: AuditReport):
        self.status = JobStatus.COMPLETED
        self.report = report
        self.updated_at = now_ist()
        self.duration_seconds = (self.updated_at - self.created_at).total_seconds()

    def mark_failed(self, error_msg: str):
        self.status = JobStatus.FAILED
        self.error = error_msg
        self.updated_at = now_ist()
        self.duration_seconds = (self.updated_at - self.created_at).total_seconds()