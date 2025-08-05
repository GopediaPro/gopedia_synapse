from fastapi import APIRouter, HTTPException, BackgroundTasks
from ..services.sync_service import SyncService
from ..services.outline_service import OutlineService
from ..dto.github_dto import GitHubSyncRequest, GitHubSyncResponse
from ..dto.outline_dto import OutlineCreateDocumentRequest, OutlineCreateDocumentResponse

router = APIRouter(prefix="/sync", tags=["Sync"])
sync_service = SyncService()
outline_service = OutlineService()


@router.post("/github-to-outline", response_model=GitHubSyncResponse)
async def sync_github_to_outline(
    request: GitHubSyncRequest,
    background_tasks: BackgroundTasks = None
):
    """GitHub 데이터를 Outline으로 동기화"""
    try:
        # 즉시 동기화 실행
        result = await sync_service.sync_github_to_outline(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/github-to-outline/background", response_model=dict)
async def sync_github_to_outline_background(
    request: GitHubSyncRequest,
    background_tasks: BackgroundTasks
):
    """GitHub 데이터를 Outline으로 백그라운드 동기화"""
    try:
        # 백그라운드 작업으로 동기화 실행
        background_tasks.add_task(sync_service.sync_github_to_outline, request)
        
        return {
            "message": "동기화 작업이 백그라운드에서 시작되었습니다.",
            "sync_type": request.sync_type,
            "state": request.state,
            "limit": request.limit
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/issue/{issue_number}", response_model=GitHubSyncResponse)
async def sync_single_issue(issue_number: int):
    """단일 GitHub Issue를 Outline으로 동기화"""
    try:
        result = await sync_service.sync_single_issue(issue_number)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pull-request/{pr_number}", response_model=GitHubSyncResponse)
async def sync_single_pull_request(pr_number: int):
    """단일 GitHub Pull Request를 Outline으로 동기화"""
    try:
        result = await sync_service.sync_single_pull_request(pr_number)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_sync_status():
    """동기화 서비스 상태 확인"""
    try:
        # Outline 컬렉션 접근 권한 확인
        collection_access = await outline_service.validate_collection_access()
        
        # 컬렉션 정보 가져오기
        collections = None
        try:
            collections_response = await outline_service.get_collections()
            collections = collections_response.get("data", [])
        except Exception:
            collections = []
        
        return {
            "status": "healthy" if collection_access else "unhealthy",
            "outline_collection_access": collection_access,
            "outline_collections_count": len(collections) if collections else 0,
            "message": "서비스가 정상적으로 작동 중입니다." if collection_access else "Outline 컬렉션 접근에 문제가 있습니다."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"상태 확인 중 오류 발생: {str(e)}"
        }


@router.get("/collections")
async def get_outline_collections():
    """Outline 컬렉션 목록 조회"""
    try:
        collections = await outline_service.get_collections()
        return collections
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test-outline-connection")
async def test_outline_connection():
    """Outline API 연결 테스트"""
    try:
        # 컬렉션 조회로 연결 테스트
        collections_response = await outline_service.get_collections()
        
        return {
            "success": True,
            "message": "Outline API 연결 성공",
            "collections_count": len(collections_response.get("data", []))
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Outline API 연결 실패: {str(e)}"
        )


@router.post("/validate-settings")
async def validate_sync_settings():
    """동기화 설정 검증"""
    from ..core.config import settings
    
    validation_results = {
        "github_token": bool(settings.github_token),
        "github_owner": bool(settings.github_owner),
        "github_repo": bool(settings.github_repo),
        "outline_api_token": bool(settings.outline_api_token),
        "outline_subdomain": bool(settings.outline_subdomain),
        "outline_domain": bool(settings.outline_domain),
        "outline_collection_id": bool(settings.outline_collection_id),
    }
    
    missing_settings = [key for key, value in validation_results.items() if not value]
    
    try:
        # Outline 컬렉션 접근 테스트
        collection_access = await outline_service.validate_collection_access()
        validation_results["outline_collection_access"] = collection_access
        
        if not collection_access:
            missing_settings.append("outline_collection_access")
    except Exception:
        validation_results["outline_collection_access"] = False
        missing_settings.append("outline_collection_access")
    
    return {
        "valid": len(missing_settings) == 0,
        "validation_results": validation_results,
        "missing_settings": missing_settings,
        "message": "모든 설정이 올바릅니다." if len(missing_settings) == 0 else f"누락된 설정: {', '.join(missing_settings)}"
    }
