import httpx
from typing import Optional, Dict, Any
from ..core.config import settings
from ..dto.outline_dto import (
    OutlineDocumentRequest,
    OutlineDocument,
    OutlineDocumentResponse
)


class OutlineRepository:
    def __init__(self):
        self.base_url = settings.outline_base_url
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {settings.outline_api_token}"
        }
    
    async def create_document(self, document_request: OutlineDocumentRequest) -> OutlineDocumentResponse:
        """Outline에 문서 생성"""
        async with httpx.AsyncClient() as client:
            try:
                # Pydantic 모델을 dict로 변환하고 alias 사용
                payload = document_request.model_dump(by_alias=True, exclude_none=True)
                
                response = await client.post(
                    f"{self.base_url}/documents.create",
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    response_data = response.json()
                    return OutlineDocumentResponse(**response_data)
                else:
                    raise Exception(f"Outline API 오류: {response.status_code} - {response.text}")
                    
            except httpx.TimeoutException:
                raise Exception("Outline API 요청 시간 초과")
            except httpx.RequestError as e:
                raise Exception(f"Outline API 연결 오류: {str(e)}")
            except Exception as e:
                raise Exception(f"문서 생성 실패: {str(e)}")
    
    async def update_document(self, document_id: str, title: str, text: str) -> OutlineDocumentResponse:
        """Outline 문서 업데이트"""
        async with httpx.AsyncClient() as client:
            try:
                payload = {
                    "id": document_id,
                    "title": title,
                    "text": text
                }
                
                response = await client.post(
                    f"{self.base_url}/documents.update",
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    response_data = response.json()
                    return OutlineDocumentResponse(**response_data)
                else:
                    raise Exception(f"Outline API 오류: {response.status_code} - {response.text}")
                    
            except httpx.TimeoutException:
                raise Exception("Outline API 요청 시간 초과")
            except httpx.RequestError as e:
                raise Exception(f"Outline API 연결 오류: {str(e)}")
            except Exception as e:
                raise Exception(f"문서 업데이트 실패: {str(e)}")
    
    async def get_document(self, document_id: str) -> Optional[OutlineDocumentResponse]:
        """문서 조회"""
        async with httpx.AsyncClient() as client:
            try:
                payload = {"id": document_id}
                
                response = await client.post(
                    f"{self.base_url}/documents.info",
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    response_data = response.json()
                    return OutlineDocumentResponse(**response_data)
                elif response.status_code == 404:
                    return None
                else:
                    raise Exception(f"Outline API 오류: {response.status_code} - {response.text}")
                    
            except httpx.TimeoutException:
                raise Exception("Outline API 요청 시간 초과")
            except httpx.RequestError as e:
                raise Exception(f"Outline API 연결 오류: {str(e)}")
            except Exception as e:
                raise Exception(f"문서 조회 실패: {str(e)}")
    
    async def search_documents(self, query: str) -> Dict[str, Any]:
        """문서 검색"""
        async with httpx.AsyncClient() as client:
            try:
                payload = {"query": query}
                
                response = await client.post(
                    f"{self.base_url}/documents.search",
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    raise Exception(f"Outline API 오류: {response.status_code} - {response.text}")
                    
            except httpx.TimeoutException:
                raise Exception("Outline API 요청 시간 초과")
            except httpx.RequestError as e:
                raise Exception(f"Outline API 연결 오류: {str(e)}")
            except Exception as e:
                raise Exception(f"문서 검색 실패: {str(e)}")
    
    async def delete_document(self, document_id: str) -> bool:
        """문서 삭제"""
        async with httpx.AsyncClient() as client:
            try:
                payload = {"id": document_id}
                
                response = await client.post(
                    f"{self.base_url}/documents.delete",
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                
                return response.status_code == 200
                    
            except httpx.TimeoutException:
                raise Exception("Outline API 요청 시간 초과")
            except httpx.RequestError as e:
                raise Exception(f"Outline API 연결 오류: {str(e)}")
            except Exception as e:
                raise Exception(f"문서 삭제 실패: {str(e)}")
    
    async def get_collections(self) -> Dict[str, Any]:
        """컬렉션 목록 가져오기"""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/collections.list",
                    headers=self.headers,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    raise Exception(f"Outline API 오류: {response.status_code} - {response.text}")
                    
            except httpx.TimeoutException:
                raise Exception("Outline API 요청 시간 초과")
            except httpx.RequestError as e:
                raise Exception(f"Outline API 연결 오류: {str(e)}")
            except Exception as e:
                raise Exception(f"컬렉션 조회 실패: {str(e)}")
