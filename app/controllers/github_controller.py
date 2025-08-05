from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime
from ..services.github_service import GitHubService
from ..dto.github_dto import GitHubIssue, GitHubPullRequest

router = APIRouter(prefix="/github", tags=["GitHub"])
github_service = GitHubService()


@router.get("/issues", response_model=List[GitHubIssue])
async def get_issues(
    state: str = Query("all", description="이슈 상태 (open, closed, all)"),
    since: Optional[datetime] = Query(None, description="이 날짜 이후 업데이트된 이슈만 가져오기"),
    limit: int = Query(100, description="최대 가져올 이슈 수", le=1000)
):
    """GitHub Issues 목록 조회"""
    try:
        issues = await github_service.fetch_issues(
            state=state,
            since=since,
            limit=limit
        )
        return issues
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/issues/{issue_number}", response_model=GitHubIssue)
async def get_issue(issue_number: int):
    """특정 GitHub Issue 조회"""
    try:
        issue = await github_service.fetch_issue_by_number(issue_number)
        if not issue:
            raise HTTPException(status_code=404, detail=f"Issue #{issue_number}를 찾을 수 없습니다.")
        return issue
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pull-requests", response_model=List[GitHubPullRequest])
async def get_pull_requests(
    state: str = Query("all", description="PR 상태 (open, closed, all)"),
    since: Optional[datetime] = Query(None, description="이 날짜 이후 업데이트된 PR만 가져오기"),
    limit: int = Query(100, description="최대 가져올 PR 수", le=1000)
):
    """GitHub Pull Requests 목록 조회"""
    try:
        prs = await github_service.fetch_pull_requests(
            state=state,
            since=since,
            limit=limit
        )
        return prs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pull-requests/{pr_number}", response_model=GitHubPullRequest)
async def get_pull_request(pr_number: int):
    """특정 GitHub Pull Request 조회"""
    try:
        pr = await github_service.fetch_pull_request_by_number(pr_number)
        if not pr:
            raise HTTPException(status_code=404, detail=f"Pull Request #{pr_number}를 찾을 수 없습니다.")
        return pr
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/issues/{issue_number}/formatted")
async def get_formatted_issue(issue_number: int):
    """GitHub Issue를 Outline 형식으로 포맷하여 반환"""
    try:
        issue = await github_service.fetch_issue_by_number(issue_number)
        if not issue:
            raise HTTPException(status_code=404, detail=f"Issue #{issue_number}를 찾을 수 없습니다.")
        
        formatted = github_service.format_issue_for_outline(issue)
        return formatted
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pull-requests/{pr_number}/formatted")
async def get_formatted_pull_request(pr_number: int):
    """GitHub Pull Request를 Outline 형식으로 포맷하여 반환"""
    try:
        pr = await github_service.fetch_pull_request_by_number(pr_number)
        if not pr:
            raise HTTPException(status_code=404, detail=f"Pull Request #{pr_number}를 찾을 수 없습니다.")
        
        formatted = github_service.format_pull_request_for_outline(pr)
        return formatted
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
