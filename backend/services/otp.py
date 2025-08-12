import random
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from models.otp import OTPCode
from core.config import settings
from core.time import now_kst

def make_code(n: int) -> str:
    return "".join(str(random.randint(0,9)) for _ in range(n))

async def create_or_update_otp(db: AsyncSession, phone: str) -> OTPCode | None:
    # rate limit
    q = select(OTPCode).where(OTPCode.phone == phone).order_by(OTPCode.created_at.desc())
    row = (await db.execute(q)).scalars().first()
    if row and (now_kst() - row.created_at).total_seconds() < settings.OTP_RESEND_SEC:
        return None
    code = make_code(settings.OTP_LEN)
    otp = OTPCode(phone=phone, code=code, ttl_sec=settings.OTP_TTL_SEC)
    db.add(otp)
    await db.commit()
    await db.refresh(otp)
    return otp

async def verify_otp(db: AsyncSession, phone: str, code: str) -> str | None:
    q = select(OTPCode).where(OTPCode.phone == phone).order_by(OTPCode.created_at.desc())
    otp = (await db.execute(q)).scalars().first()
    if not otp:
        return "OTP_INVALID"
    elapsed = (now_kst() - otp.created_at).total_seconds()
    if elapsed > otp.ttl_sec:
        return "OTP_EXPIRED"
    if otp.code != code:
        return "OTP_INVALID"
    # consume
    await db.execute(delete(OTPCode).where(OTPCode.phone == phone))
    await db.commit()
    return None
