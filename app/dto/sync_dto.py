from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SyncJobRequest(BaseModel):
    sync_type: str  # "issues", "pull_requests", "both"
    state: Optional[str] = "all"
    since: Optional[datetime] = None
    limit: Optional[int] = 100
    schedule: Optional[str] = None  # "once", "daily", "weekly"


class SyncJobResponse(BaseModel):
    job_id: str
    status: str  # "pending", "running", "completed", "failed"
    sync_type: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    synced_count: int = 0
    errors: List[str] = []
    message: str


class BulkSyncRequest(BaseModel):
    issue_numbers: Optional[List[int]] = None
    pr_numbers: Optional[List[int]] = None
    force_update: bool = False  # 기존 문서가 있어도 강제 업데이트


class BulkSyncResponse(BaseModel):
    success: bool
    message: str
    total_requested: int
    synced_count: int
    skipped_count: int
    failed_count: int
    results: List[dict] = []
    errors: List[str] = []


class SyncStats(BaseModel):
    total_synced: int
    issues_synced: int
    prs_synced: int
    last_sync_at: Optional[datetime] = None
    sync_errors: int = 0


class WebhookEvent(BaseModel):
    event_type: str  # "issues", "pull_request"
    action: str  # "opened", "closed", "edited", etc.
    number: int
    repository: str
    sender: str
