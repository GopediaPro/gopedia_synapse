from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from contextlib import asynccontextmanager

from .core.config import settings
from .controllers.github_controller import router as github_router
from .controllers.sync_controller import router as sync_router

# 로깅 설정
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 생명주기 관리"""
    # 시작 시 실행
    logger.info(f"🚀 {settings.app_name} v{settings.app_version} 시작")
    logger.info(f"Debug 모드: {settings.debug}")
    yield
    # 종료 시 실행
    logger.info("애플리케이션 종료")


# FastAPI 앱 생성
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="GitHub Issues/PRs를 Outline Wiki로 동기화하는 서비스",
    debug=settings.debug,
    lifespan=lifespan
)

# CORS 미들웨어 추가
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 전역 예외 처리기
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"예기치 않은 오류 발생: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "내부 서버 오류가 발생했습니다."}
    )


# 라우터 등록
app.include_router(github_router)
app.include_router(sync_router)


# 기본 엔드포인트
@app.get("/")
async def root():
    """서비스 정보 반환"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "GitHub Issues/PRs를 Outline Wiki로 동기화하는 서비스",
        "status": "healthy",
        "docs_url": "/docs",
        "redoc_url": "/redoc"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {
        "status": "healthy",
        "timestamp": "2025-01-01T00:00:00Z",
        "version": settings.app_version
    }


@app.get("/info")
async def app_info():
    """애플리케이션 정보"""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "debug": settings.debug,
        "log_level": settings.log_level,
        "github_repo": f"{settings.github_owner}/{settings.github_repo}",
        "outline_domain": f"{settings.outline_subdomain}.{settings.outline_domain}"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
