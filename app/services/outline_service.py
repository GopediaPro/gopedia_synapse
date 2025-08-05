from typing import Optional, Dict, Any
from ..repositories.outline_repository import OutlineRepository
from ..dto.outline_dto import (
    OutlineDocumentRequest,
    OutlineDocumentResponse,
    OutlineCreateDocumentRequest,
    OutlineCreateDocumentResponse
)
from ..core.config import settings


class OutlineService:
    def __init__(self):
        self.outline_repo = OutlineRepository()
    
    async def create_document_from_github(
        self, 
        request: OutlineCreateDocumentRequest
    ) -> OutlineCreateDocumentResponse:
        """GitHub 데이터로 Outline 문서 생성"""
        try:
            # 컬렉션 ID 설정 (환경변수 우선, 요청값 차순)
            collection_id = request.collection_id or settings.outline_collection_id
            if not collection_id:
                return OutlineCreateDocumentResponse(
                    success=False,
                    message="컬렉션 ID가 설정되지 않았습니다.",
                    errors=["COLLECTION_ID_MISSING"]
                )
            
            # Outline 문서 요청 객체 생성
            outline_request = OutlineDocumentRequest(
                title=request.title,
                text=request.content,
                collection_id=collection_id,
                publish=True
            )
            
            # 문서 생성
            response = await self.outline_repo.create_document(outline_request)
            
            # 성공 응답 생성
            document_url = f"https://{settings.outline_subdomain}.{settings.outline_domain}/doc/{response.data.url_id}"
            
            return OutlineCreateDocumentResponse(
                success=True,
                message="문서가 성공적으로 생성되었습니다.",
                document_id=response.data.id,
                document_url=document_url
            )
            
        except Exception as e:
            return OutlineCreateDocumentResponse(
                success=False,
                message=f"문서 생성 실패: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_document(
        self, 
        document_id: str, 
        title: str, 
        content: str
    ) -> OutlineCreateDocumentResponse:
        """문서 업데이트"""
        try:
            response = await self.outline_repo.update_document(document_id, title, content)
            
            document_url = f"https://{settings.outline_subdomain}.{settings.outline_domain}/doc/{response.data.url_id}"
            
            return OutlineCreateDocumentResponse(
                success=True,
                message="문서가 성공적으로 업데이트되었습니다.",
                document_id=response.data.id,
                document_url=document_url
            )
            
        except Exception as e:
            return OutlineCreateDocumentResponse(
                success=False,
                message=f"문서 업데이트 실패: {str(e)}",
                errors=[str(e)]
            )
    
    async def get_document(self, document_id: str) -> Optional[OutlineDocumentResponse]:
        """문서 조회"""
        try:
            return await self.outline_repo.get_document(document_id)
        except Exception as e:
            raise Exception(f"문서 조회 실패: {str(e)}")
    
    async def search_documents_by_github_info(
        self, 
        github_type: str, 
        github_number: int
    ) -> Optional[Dict[str, Any]]:
        """GitHub 정보로 기존 문서 검색"""
        try:
            # GitHub 이슈/PR 번호로 문서 검색
            search_query = f"{github_type} #{github_number}"
            results = await self.outline_repo.search_documents(search_query)
            
            if results.get("data") and len(results["data"]) > 0:
                # 정확한 매치 찾기
                for doc in results["data"]:
                    title = doc.get("title", "")
                    if f"#{github_number}:" in title and github_type.upper() in title.upper():
                        return doc
            
            return None
            
        except Exception as e:
            raise Exception(f"문서 검색 실패: {str(e)}")
    
    async def delete_document(self, document_id: str) -> bool:
        """문서 삭제"""
        try:
            return await self.outline_repo.delete_document(document_id)
        except Exception as e:
            raise Exception(f"문서 삭제 실패: {str(e)}")
    
    async def get_collections(self) -> Dict[str, Any]:
        """컬렉션 목록 가져오기"""
        try:
            return await self.outline_repo.get_collections()
        except Exception as e:
            raise Exception(f"컬렉션 조회 실패: {str(e)}")
    
    async def validate_collection_access(self, collection_id: str = None) -> bool:
        """컬렉션 접근 권한 확인"""
        try:
            target_collection_id = collection_id or settings.outline_collection_id
            collections_response = await self.get_collections()
            
            if not collections_response.get("data"):
                return False
            
            # 해당 컬렉션이 존재하는지 확인
            for collection in collections_response["data"]:
                if collection.get("id") == target_collection_id:
                    return True
            
            return False
            
        except Exception:
            return False
