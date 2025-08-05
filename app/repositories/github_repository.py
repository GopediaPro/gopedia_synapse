import httpx
from typing import List, Optional
from datetime import datetime
from github import Github
from ..core.config import settings
from ..dto.github_dto import GitHubIssue, GitHubPullRequest, GitHubUser, GitHubLabel


class GitHubRepository:
    def __init__(self):
        self.github = Github(settings.github_token)
        self.repo = self.github.get_repo(f"{settings.github_owner}/{settings.github_repo}")
    
    async def get_issues(
        self, 
        state: str = "all", 
        since: Optional[datetime] = None,
        limit: Optional[int] = 100
    ) -> List[GitHubIssue]:
        """GitHub Issues 가져오기"""
        try:
            issues = self.repo.get_issues(
                state=state,
                since=since,
                sort="updated",
                direction="desc"
            )
            
            result = []
            count = 0
            for issue in issues:
                if limit and count >= limit:
                    break
                
                # Pull Request는 제외 (GitHub API에서 이슈로 반환되므로)
                if issue.pull_request:
                    continue
                
                github_issue = GitHubIssue(
                    id=issue.id,
                    number=issue.number,
                    title=issue.title,
                    body=issue.body or "",
                    state=issue.state,
                    user=GitHubUser(
                        id=issue.user.id,
                        login=issue.user.login,
                        avatar_url=issue.user.avatar_url,
                        html_url=issue.user.html_url
                    ),
                    labels=[
                        GitHubLabel(
                            id=label.id,
                            name=label.name,
                            color=label.color,
                            description=label.description
                        ) for label in issue.labels
                    ],
                    assignees=[
                        GitHubUser(
                            id=assignee.id,
                            login=assignee.login,
                            avatar_url=assignee.avatar_url,
                            html_url=assignee.html_url
                        ) for assignee in issue.assignees
                    ],
                    created_at=issue.created_at,
                    updated_at=issue.updated_at,
                    closed_at=issue.closed_at,
                    html_url=issue.html_url
                )
                result.append(github_issue)
                count += 1
            
            return result
        except Exception as e:
            raise Exception(f"GitHub Issues 가져오기 실패: {str(e)}")
    
    async def get_pull_requests(
        self, 
        state: str = "all", 
        since: Optional[datetime] = None,
        limit: Optional[int] = 100
    ) -> List[GitHubPullRequest]:
        """GitHub Pull Requests 가져오기"""
        try:
            pulls = self.repo.get_pulls(
                state=state,
                sort="updated",
                direction="desc"
            )
            
            result = []
            count = 0
            for pr in pulls:
                if limit and count >= limit:
                    break
                
                # since 필터링
                if since and pr.updated_at < since:
                    continue
                
                github_pr = GitHubPullRequest(
                    id=pr.id,
                    number=pr.number,
                    title=pr.title,
                    body=pr.body or "",
                    state=pr.state,
                    user=GitHubUser(
                        id=pr.user.id,
                        login=pr.user.login,
                        avatar_url=pr.user.avatar_url,
                        html_url=pr.user.html_url
                    ),
                    labels=[
                        GitHubLabel(
                            id=label.id,
                            name=label.name,
                            color=label.color,
                            description=label.description
                        ) for label in pr.labels
                    ],
                    assignees=[
                        GitHubUser(
                            id=assignee.id,
                            login=assignee.login,
                            avatar_url=assignee.avatar_url,
                            html_url=assignee.html_url
                        ) for assignee in pr.assignees
                    ],
                    created_at=pr.created_at,
                    updated_at=pr.updated_at,
                    closed_at=pr.closed_at,
                    merged_at=pr.merged_at,
                    html_url=pr.html_url,
                    head={
                        "ref": pr.head.ref,
                        "sha": pr.head.sha,
                        "repo": pr.head.repo.full_name if pr.head.repo else None
                    },
                    base={
                        "ref": pr.base.ref,
                        "sha": pr.base.sha,
                        "repo": pr.base.repo.full_name if pr.base.repo else None
                    },
                    draft=pr.draft
                )
                result.append(github_pr)
                count += 1
            
            return result
        except Exception as e:
            raise Exception(f"GitHub Pull Requests 가져오기 실패: {str(e)}")
    
    async def get_issue_by_number(self, issue_number: int) -> Optional[GitHubIssue]:
        """특정 이슈 번호로 이슈 가져오기"""
        try:
            issue = self.repo.get_issue(issue_number)
            
            if issue.pull_request:
                return None
            
            return GitHubIssue(
                id=issue.id,
                number=issue.number,
                title=issue.title,
                body=issue.body or "",
                state=issue.state,
                user=GitHubUser(
                    id=issue.user.id,
                    login=issue.user.login,
                    avatar_url=issue.user.avatar_url,
                    html_url=issue.user.html_url
                ),
                labels=[
                    GitHubLabel(
                        id=label.id,
                        name=label.name,
                        color=label.color,
                        description=label.description
                    ) for label in issue.labels
                ],
                assignees=[
                    GitHubUser(
                        id=assignee.id,
                        login=assignee.login,
                        avatar_url=assignee.avatar_url,
                        html_url=assignee.html_url
                    ) for assignee in issue.assignees
                ],
                created_at=issue.created_at,
                updated_at=issue.updated_at,
                closed_at=issue.closed_at,
                html_url=issue.html_url
            )
        except Exception as e:
            raise Exception(f"GitHub Issue 가져오기 실패: {str(e)}")
    
    async def get_pull_request_by_number(self, pr_number: int) -> Optional[GitHubPullRequest]:
        """특정 PR 번호로 Pull Request 가져오기"""
        try:
            pr = self.repo.get_pull(pr_number)
            
            return GitHubPullRequest(
                id=pr.id,
                number=pr.number,
                title=pr.title,
                body=pr.body or "",
                state=pr.state,
                user=GitHubUser(
                    id=pr.user.id,
                    login=pr.user.login,
                    avatar_url=pr.user.avatar_url,
                    html_url=pr.user.html_url
                ),
                labels=[
                    GitHubLabel(
                        id=label.id,
                        name=label.name,
                        color=label.color,
                        description=label.description
                    ) for label in pr.labels
                ],
                assignees=[
                    GitHubUser(
                        id=assignee.id,
                        login=assignee.login,
                        avatar_url=assignee.avatar_url,
                        html_url=assignee.html_url
                    ) for assignee in pr.assignees
                ],
                created_at=pr.created_at,
                updated_at=pr.updated_at,
                closed_at=pr.closed_at,
                merged_at=pr.merged_at,
                html_url=pr.html_url,
                head={
                    "ref": pr.head.ref,
                    "sha": pr.head.sha,
                    "repo": pr.head.repo.full_name if pr.head.repo else None
                },
                base={
                    "ref": pr.base.ref,
                    "sha": pr.base.sha,
                    "repo": pr.base.repo.full_name if pr.base.repo else None
                },
                draft=pr.draft
            )
        except Exception as e:
            raise Exception(f"GitHub Pull Request 가져오기 실패: {str(e)}")
