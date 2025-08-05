from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class GitHubUser(BaseModel):
    id: int
    login: str
    avatar_url: str
    html_url: str


class GitHubLabel(BaseModel):
    id: int
    name: str
    color: str
    description: Optional[str] = None


class GitHubIssue(BaseModel):
    id: int
    number: int
    title: str
    body: Optional[str] = None
    state: str
    user: GitHubUser
    labels: List[GitHubLabel]
    assignees: List[GitHubUser]
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime] = None
    html_url: str


class GitHubPullRequest(BaseModel):
    id: int
    number: int
    title: str
    body: Optional[str] = None
    state: str
    user: GitHubUser
    labels: List[GitHubLabel]
    assignees: List[GitHubUser]
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime] = None
    merged_at: Optional[datetime] = None
    html_url: str
    head: dict
    base: dict
    draft: bool


class GitHubSyncRequest(BaseModel):
    sync_type: str  # "issues", "pull_requests", or "both"
    state: Optional[str] = "all"  # "open", "closed", or "all"
    since: Optional[datetime] = None
    limit: Optional[int] = 100


class GitHubSyncResponse(BaseModel):
    success: bool
    message: str
    synced_count: int
    errors: List[str] = []
