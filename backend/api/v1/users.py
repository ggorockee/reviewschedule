from fastapi import APIRouter, Depends, Header
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.config import settings
from core.responses import ok
from core.exceptions import AppError
from db.session import get_session
from models.user import User
from schemas.user import UserOut
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Security
from api.v1.security import bearer

router = APIRouter(prefix="/users", tags=["users"])

# bearer = HTTPBearer(auto_error=False)

def _get_user_id_from_access(auth: str | None) -> str:
    # if not auth or not auth.startswith("Bearer "):
    #     raise AppError(401, "OOPS")
    # token = auth.split(" ", 1)[1]
    token = auth
    try:
        data = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALG])
        if data.get("scope") != "access":
            raise AppError(401, "OOPS")
        return int(data["sub"])
    except JWTError:
        raise AppError(401, "OOPS")

@router.get("/me", response_model=UserOut)
async def me(
    creds: HTTPAuthorizationCredentials | None = Security(bearer), 
    db: AsyncSession = Depends(get_session)
    ):
    if not creds:
        raise AppError(401, "OOPS")
    token = creds.credentials
    
    uid = _get_user_id_from_access(token)
    user = (await db.execute(select(User).where(User.id == uid))).scalars().first()
    if not user:
        raise AppError(404, "OOPS")
    return user  # pydantic가 KST 타임존 포함으로 직렬화
