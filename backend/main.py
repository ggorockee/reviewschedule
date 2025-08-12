from fastapi import FastAPI
from contextlib import asynccontextmanager

from api.v1.router import api_router
from core.config import settings
from core.exceptions import app_error_handler, http_error_handler, AppError, validation_error_handler
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException

from models.mixins import Base
from db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # === startup ===
    async with engine.begin() as conn:
        # 데모/개발용: 스키마 자동 생성
        await conn.run_sync(Base.metadata.create_all)
    yield
    # === shutdown ===
    # SQLAlchemy AsyncEngine 자원 정리
    await engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
    docs_url=f"{settings.API_PREFIX}/docs",
    openapi_url=f"{settings.API_PREFIX}/openapi.json"
)

# 예외 핸들러 (친근 메시지)
app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(HTTPException, http_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)

# /v1 프리픽스
app.include_router(api_router, prefix=settings.API_PREFIX)
