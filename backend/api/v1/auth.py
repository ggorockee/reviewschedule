from fastapi import APIRouter, Depends  # <<< changed (Header 제거)
from fastapi import Security            # <<< changed
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials  # <<< changed
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt, JWTError

from db.session import get_session
from core.config import settings
from core.security import hash_password, verify_password, issue_access_refresh, make_registration_token, make_jwt
from core.responses import ok
from core.exceptions import AppError
from core.messages import MESSAGES
from models.user import User
from models.social import SocialAccount
from services.otp import create_or_update_otp, verify_otp
from services.sms import send_otp_sms
from schemas.auth import OTPRequest, OTPVerify, TermsAccept, SelectType, Register, Login, SocialLogin
from services.social_google import verify_google_id_token
from services.social_naver import fetch_naver_userinfo
from services.social_kakao import fetch_kakao_userinfo
from api.v1.security import bearer

router = APIRouter(prefix="/auth", tags=["auth"])

# ------------------------------------------------------------------
# 회원가입 토큰(Security) 의존성  👉 Swagger의 Authorize로 한 번만 세팅해서 사용
# ------------------------------------------------------------------

def get_registration_subject(
    creds: HTTPAuthorizationCredentials | None = Security(bearer),
) -> str:
    if not creds:
        raise AppError(401, "OOPS")
    token = creds.credentials
    try:
        # <<< changed: settings._KEY -> settings.JWT_SECRET_KEY
        data = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALG])
    except JWTError:
        raise AppError(401, "OOPS")
    if data.get("scope") != "registration":
        raise AppError(401, "OOPS")
    return data["sub"]  # phone

@router.post("/request-otp")
async def request_otp(payload: OTPRequest, db: AsyncSession = Depends(get_session)):
    otp = await create_or_update_otp(db, payload.phone)
    if not otp:
        raise AppError(429, "OTP_TOO_SOON")
    await send_otp_sms(payload.phone, otp.code)
    return ok(code="OTP_SENT")

@router.post("/verify-otp")
async def verify_otp_code(payload: OTPVerify, db: AsyncSession = Depends(get_session)):
    err = await verify_otp(db, payload.phone, payload.code)
    if err:
        raise AppError(400, err)
    token = make_registration_token(payload.phone)
    return ok({"registration_token": token})

@router.post("/accept-terms", summary="약관 동의(회원가입 세션)")
async def accept_terms(
    payload: TermsAccept,
    reg_sub: str = Depends(get_registration_subject),          # <<< changed
    db: AsyncSession = Depends(get_session),
):
    if not (payload.service and payload.privacy):
        raise AppError(400, "TERMS_NEEDED")
    return ok()  # 필요하면 ok(code="TERMS_OK")

@router.post("/select-type", summary="가입 유형 선택")
async def select_type(
    _: SelectType,
    reg_sub: str = Depends(get_registration_subject),          # <<< changed
):
    return ok()

@router.post("/register", summary="회원가입 완료(이메일/비번 등록)")
async def register(
    payload: Register,
    reg_sub: str = Depends(get_registration_subject),          # <<< changed
    db: AsyncSession = Depends(get_session),
):
    phone = reg_sub  # verify-otp에서 넣어둔 phone
    # 이메일 중복 검사
    exists = (await db.execute(select(User).where(User.email == payload.email))).scalars().first()
    if exists:
        raise AppError(409, "EMAIL_IN_USE")

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
        phone=phone,
        terms_ok=True
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    tokens = issue_access_refresh(str(user.id))
    return ok({ "user": {"id": str(user.id), "email": user.email}, **tokens })

@router.post("/login")
async def login(payload: Login, db: AsyncSession = Depends(get_session)):
    user = (await db.execute(select(User).where(User.email == payload.email))).scalars().first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise AppError(401, "LOGIN_BAD")
    return ok(issue_access_refresh(str(user.id)))

# ---- Social Login ----
@router.post("/social/google")
async def login_google(body: SocialLogin, db: AsyncSession = Depends(get_session)):
    info = verify_google_id_token(body.token)
    if not info:
        raise AppError(401, "SOCIAL_BAD_TOKEN")
    return await _social_upsert_and_issue(db, "google", info["sub"], info.get("email"), info.get("name"))

@router.post("/social/naver")
async def login_naver(body: SocialLogin, db: AsyncSession = Depends(get_session)):
    info = await fetch_naver_userinfo(body.token)
    if not info:
        raise AppError(401, "SOCIAL_BAD_TOKEN")
    return await _social_upsert_and_issue(db, "naver", info["sub"], info.get("email"), info.get("name"))

@router.post("/social/kakao")
async def login_kakao(body: SocialLogin, db: AsyncSession = Depends(get_session)):
    info = await fetch_kakao_userinfo(body.token)
    if not info:
        raise AppError(401, "SOCIAL_BAD_TOKEN")
    return await _social_upsert_and_issue(db, "kakao", info["sub"], info.get("email"), info.get("name"))

async def _social_upsert_and_issue(db: AsyncSession, provider: str, subject: str, email: str | None, name: str | None):
    # 소셜 계정이 이미 있으면 해당 유저로 로그인, 아니면 유저 생성 or 가입 플로우 연결
    social = (await db.execute(select(SocialAccount).where(SocialAccount.provider == provider, SocialAccount.subject == subject))).scalars().first()
    if social:
        return ok(issue_access_refresh(str(social.user_id)))

    if settings.REQUIRE_PHONE_ON_SOCIAL_SIGNUP:
        # 소셜만으로는 가입 불가: 가입 토큰 발급해서 기존 OTP 플로우로 연결
        reg = make_jwt(email or subject, "registration", settings.REG_TOKEN_EX)
        return ok({"registration_token": reg})

    # 바로 유저 생성(이메일이 없다면 임시)
    user = (await db.execute(select(User).where(User.email == email))).scalars().first() if email else None
    if not user:
        user = User(email=email or f"{provider}_{subject}@noemail.local", full_name=name, password_hash=hash_password(subject) , terms_ok=True)
        db.add(user)
        await db.flush()
    social = SocialAccount(provider=provider, subject=subject, email=email, name=name, user_id=user.id)
    db.add(social)
    await db.commit()
    return ok(issue_access_refresh(str(user.id)))
