from typing import List, Optional
from datetime import datetime
from ..repositories.github_repository import GitHubRepository
from ..dto.github_dto import GitHubIssue, GitHubPullRequest


class GitHubService:
    def __init__(self):
        self.github_repo = GitHubRepository()
    
    async def fetch_issues(
        self, 
        state: str = "all", 
        since: Optional[datetime] = None,
        limit: Optional[int] = 100
    ) -> List[GitHubIssue]:
        """GitHub Issues 가져오기"""
        return await self.github_repo.get_issues(state, since, limit)
    
    async def fetch_pull_requests(
        self, 
        state: str = "all", 
        since: Optional[datetime] = None,
        limit: Optional[int] = 100
    ) -> List[GitHubPullRequest]:
        """GitHub Pull Requests 가져오기"""
        return await self.github_repo.get_pull_requests(state, since, limit)
    
    async def fetch_issue_by_number(self, issue_number: int) -> Optional[GitHubIssue]:
        """특정 Issue 가져오기"""
        return await self.github_repo.get_issue_by_number(issue_number)
    
    async def fetch_pull_request_by_number(self, pr_number: int) -> Optional[GitHubPullRequest]:
        """특정 Pull Request 가져오기"""
        return await self.github_repo.get_pull_request_by_number(pr_number)
    
    def format_issue_for_outline(self, issue: GitHubIssue) -> dict:
        """GitHub Issue를 Outline 문서용으로 포맷"""
        labels_text = ", ".join([f"`{label.name}`" for label in issue.labels])
        assignees_text = ", ".join([f"@{assignee.login}" for assignee in issue.assignees])
        
        content = f"""# GitHub Issue #{issue.number}: {issue.title}

## 📋 기본 정보
- **상태**: {issue.state.upper()}
- **작성자**: [@{issue.user.login}]({issue.user.html_url})
- **생성일**: {issue.created_at.strftime('%Y-%m-%d %H:%M:%S')}
- **수정일**: {issue.updated_at.strftime('%Y-%m-%d %H:%M:%S')}
- **GitHub URL**: [{issue.html_url}]({issue.html_url})

## 🏷️ 라벨
{labels_text if labels_text else "없음"}

## 👥 담당자
{assignees_text if assignees_text else "없음"}

## 📝 내용

{issue.body if issue.body else "*내용이 없습니다.*"}

---
*이 문서는 GitHub Issue에서 자동으로 동기화되었습니다.*
"""
        
        return {
            "title": f"Issue #{issue.number}: {issue.title}",
            "content": content,
            "github_type": "issue",
            "github_id": issue.id,
            "github_number": issue.number
        }
    
    def format_pull_request_for_outline(self, pr: GitHubPullRequest) -> dict:
        """GitHub Pull Request를 Outline 문서용으로 포맷"""
        labels_text = ", ".join([f"`{label.name}`" for label in pr.labels])
        assignees_text = ", ".join([f"@{assignee.login}" for assignee in pr.assignees])
        
        status_emoji = "🔀" if pr.state == "open" else "✅" if pr.merged_at else "❌"
        status_text = "열림" if pr.state == "open" else "병합됨" if pr.merged_at else "닫힌"
        
        content = f"""# {status_emoji} Pull Request #{pr.number}: {pr.title}

## 📋 기본 정보
- **상태**: {status_text}
- **작성자**: [@{pr.user.login}]({pr.user.html_url})
- **생성일**: {pr.created_at.strftime('%Y-%m-%d %H:%M:%S')}
- **수정일**: {pr.updated_at.strftime('%Y-%m-%d %H:%M:%S')}
{f"- **병합일**: {pr.merged_at.strftime('%Y-%m-%d %H:%M:%S')}" if pr.merged_at else ""}
- **GitHub URL**: [{pr.html_url}]({pr.html_url})
- **초안**: {"예" if pr.draft else "아니오"}

## 🌿 브랜치 정보
- **From**: `{pr.head['ref']}` ({pr.head['sha'][:8]})
- **To**: `{pr.base['ref']}` ({pr.base['sha'][:8]})

## 🏷️ 라벨
{labels_text if labels_text else "없음"}

## 👥 담당자
{assignees_text if assignees_text else "없음"}

## 📝 내용

{pr.body if pr.body else "*내용이 없습니다.*"}

---
*이 문서는 GitHub Pull Request에서 자동으로 동기화되었습니다.*
"""
        
        return {
            "title": f"PR #{pr.number}: {pr.title}",
            "content": content,
            "github_type": "pull_request",
            "github_id": pr.id,
            "github_number": pr.number
        }
