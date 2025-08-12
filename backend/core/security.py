from datetime import timedelta
from jose import jwt
from passlib.context import CryptContext
from core.config import settings
from core.time import now_kst

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(raw: str) -> str:
    return pwd_ctx.hash(raw)

def verify_password(raw: str, hashed: str) -> bool:
    return pwd_ctx.verify(raw, hashed)

def make_jwt(sub: str, scope: str, exp_seconds: int):
    now = now_kst()
    payload = {
        "sub": sub, 
        "scope": scope, 
        "iat": int(now.timestamp()), 
        "exp": int((now + timedelta(seconds=exp_seconds)).timestamp())
        }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALG)

def issue_access_refresh(user_id: str):
    return {
        "access_token": make_jwt(user_id, "access", settings.ACCESS_TOKEN_EX),
        "refresh_token": make_jwt(user_id, "refresh", settings.REFRESH_TOKEN_EX),
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EX
    }

def make_registration_token(phone: str):
    # 회원가입 세션 토큰
    return make_jwt(phone, "registration", settings.REG_TOKEN_EX)