from typing import List, Optional
from datetime import datetime
from ..services.github_service import GitHubService
from ..services.outline_service import OutlineService
from ..dto.github_dto import GitHubSyncRequest, GitHubSyncResponse
from ..dto.outline_dto import OutlineCreateDocumentRequest


class SyncService:
    def __init__(self):
        self.github_service = GitHubService()
        self.outline_service = OutlineService()
    
    async def sync_github_to_outline(self, request: GitHubSyncRequest) -> GitHubSyncResponse:
        """GitHub 데이터를 Outline으로 동기화"""
        synced_count = 0
        errors = []
        
        try:
            # 컬렉션 접근 권한 확인
            if not await self.outline_service.validate_collection_access():
                return GitHubSyncResponse(
                    success=False,
                    message="Outline 컬렉션에 접근할 수 없습니다. 설정을 확인해주세요.",
                    synced_count=0,
                    errors=["COLLECTION_ACCESS_DENIED"]
                )
            
            # Issues 동기화
            if request.sync_type in ["issues", "both"]:
                try:
                    issues = await self.github_service.fetch_issues(
                        state=request.state,
                        since=request.since,
                        limit=request.limit
                    )
                    
                    for issue in issues:
                        try:
                            # 기존 문서 확인
                            existing_doc = await self.outline_service.search_documents_by_github_info(
                                "Issue", issue.number
                            )
                            
                            # 문서 포맷팅
                            formatted_data = self.github_service.format_issue_for_outline(issue)
                            
                            if existing_doc:
                                # 기존 문서 업데이트
                                result = await self.outline_service.update_document(
                                    existing_doc["id"],
                                    formatted_data["title"],
                                    formatted_data["content"]
                                )
                            else:
                                # 새 문서 생성
                                outline_request = OutlineCreateDocumentRequest(
                                    github_type=formatted_data["github_type"],
                                    github_id=formatted_data["github_id"],
                                    title=formatted_data["title"],
                                    content=formatted_data["content"]
                                )
                                result = await self.outline_service.create_document_from_github(outline_request)
                            
                            if result.success:
                                synced_count += 1
                            else:
                                errors.extend(result.errors)
                                
                        except Exception as e:
                            errors.append(f"Issue #{issue.number} 동기화 실패: {str(e)}")
                            
                except Exception as e:
                    errors.append(f"Issues 가져오기 실패: {str(e)}")
            
            # Pull Requests 동기화
            if request.sync_type in ["pull_requests", "both"]:
                try:
                    prs = await self.github_service.fetch_pull_requests(
                        state=request.state,
                        since=request.since,
                        limit=request.limit
                    )
                    
                    for pr in prs:
                        try:
                            # 기존 문서 확인
                            existing_doc = await self.outline_service.search_documents_by_github_info(
                                "PR", pr.number
                            )
                            
                            # 문서 포맷팅
                            formatted_data = self.github_service.format_pull_request_for_outline(pr)
                            
                            if existing_doc:
                                # 기존 문서 업데이트
                                result = await self.outline_service.update_document(
                                    existing_doc["id"],
                                    formatted_data["title"],
                                    formatted_data["content"]
                                )
                            else:
                                # 새 문서 생성
                                outline_request = OutlineCreateDocumentRequest(
                                    github_type=formatted_data["github_type"],
                                    github_id=formatted_data["github_id"],
                                    title=formatted_data["title"],
                                    content=formatted_data["content"]
                                )
                                result = await self.outline_service.create_document_from_github(outline_request)
                            
                            if result.success:
                                synced_count += 1
                            else:
                                errors.extend(result.errors)
                                
                        except Exception as e:
                            errors.append(f"PR #{pr.number} 동기화 실패: {str(e)}")
                            
                except Exception as e:
                    errors.append(f"Pull Requests 가져오기 실패: {str(e)}")
            
            # 결과 반환
            success = synced_count > 0 or len(errors) == 0
            message = f"동기화 완료: {synced_count}개 항목 처리"
            if errors:
                message += f", {len(errors)}개 오류 발생"
            
            return GitHubSyncResponse(
                success=success,
                message=message,
                synced_count=synced_count,
                errors=errors
            )
            
        except Exception as e:
            return GitHubSyncResponse(
                success=False,
                message=f"동기화 실패: {str(e)}",
                synced_count=synced_count,
                errors=[str(e)]
            )
    
    async def sync_single_issue(self, issue_number: int) -> GitHubSyncResponse:
        """단일 Issue 동기화"""
        try:
            # 컬렉션 접근 권한 확인
            if not await self.outline_service.validate_collection_access():
                return GitHubSyncResponse(
                    success=False,
                    message="Outline 컬렉션에 접근할 수 없습니다.",
                    synced_count=0,
                    errors=["COLLECTION_ACCESS_DENIED"]
                )
            
            # Issue 가져오기
            issue = await self.github_service.fetch_issue_by_number(issue_number)
            if not issue:
                return GitHubSyncResponse(
                    success=False,
                    message=f"Issue #{issue_number}를 찾을 수 없습니다.",
                    synced_count=0,
                    errors=["ISSUE_NOT_FOUND"]
                )
            
            # 기존 문서 확인
            existing_doc = await self.outline_service.search_documents_by_github_info(
                "Issue", issue.number
            )
            
            # 문서 포맷팅
            formatted_data = self.github_service.format_issue_for_outline(issue)
            
            if existing_doc:
                # 기존 문서 업데이트
                result = await self.outline_service.update_document(
                    existing_doc["id"],
                    formatted_data["title"],
                    formatted_data["content"]
                )
                message = f"Issue #{issue_number} 문서가 업데이트되었습니다."
            else:
                # 새 문서 생성
                outline_request = OutlineCreateDocumentRequest(
                    github_type=formatted_data["github_type"],
                    github_id=formatted_data["github_id"],
                    title=formatted_data["title"],
                    content=formatted_data["content"]
                )
                result = await self.outline_service.create_document_from_github(outline_request)
                message = f"Issue #{issue_number} 문서가 생성되었습니다."
            
            if result.success:
                return GitHubSyncResponse(
                    success=True,
                    message=message,
                    synced_count=1,
                    errors=[]
                )
            else:
                return GitHubSyncResponse(
                    success=False,
                    message=result.message,
                    synced_count=0,
                    errors=result.errors
                )
                
        except Exception as e:
            return GitHubSyncResponse(
                success=False,
                message=f"Issue #{issue_number} 동기화 실패: {str(e)}",
                synced_count=0,
                errors=[str(e)]
            )
    
    async def sync_single_pull_request(self, pr_number: int) -> GitHubSyncResponse:
        """단일 Pull Request 동기화"""
        try:
            # 컬렉션 접근 권한 확인
            if not await self.outline_service.validate_collection_access():
                return GitHubSyncResponse(
                    success=False,
                    message="Outline 컬렉션에 접근할 수 없습니다.",
                    synced_count=0,
                    errors=["COLLECTION_ACCESS_DENIED"]
                )
            
            # Pull Request 가져오기
            pr = await self.github_service.fetch_pull_request_by_number(pr_number)
            if not pr:
                return GitHubSyncResponse(
                    success=False,
                    message=f"Pull Request #{pr_number}를 찾을 수 없습니다.",
                    synced_count=0,
                    errors=["PR_NOT_FOUND"]
                )
            
            # 기존 문서 확인
            existing_doc = await self.outline_service.search_documents_by_github_info(
                "PR", pr.number
            )
            
            # 문서 포맷팅
            formatted_data = self.github_service.format_pull_request_for_outline(pr)
            
            if existing_doc:
                # 기존 문서 업데이트
                result = await self.outline_service.update_document(
                    existing_doc["id"],
                    formatted_data["title"],
                    formatted_data["content"]
                )
                message = f"Pull Request #{pr_number} 문서가 업데이트되었습니다."
            else:
                # 새 문서 생성
                outline_request = OutlineCreateDocumentRequest(
                    github_type=formatted_data["github_type"],
                    github_id=formatted_data["github_id"],
                    title=formatted_data["title"],
                    content=formatted_data["content"]
                )
                result = await self.outline_service.create_document_from_github(outline_request)
                message = f"Pull Request #{pr_number} 문서가 생성되었습니다."
            
            if result.success:
                return GitHubSyncResponse(
                    success=True,
                    message=message,
                    synced_count=1,
                    errors=[]
                )
            else:
                return GitHubSyncResponse(
                    success=False,
                    message=result.message,
                    synced_count=0,
                    errors=result.errors
                )
                
        except Exception as e:
            return GitHubSyncResponse(
                success=False,
                message=f"Pull Request #{pr_number} 동기화 실패: {str(e)}",
                synced_count=0,
                errors=[str(e)]
            )
