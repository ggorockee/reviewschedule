from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer
from models.mixins import Base, KSTTimestampMixin

class OTPCode(Base, KSTTimestampMixin):
    __tablename__ = "otp_codes"
    phone: Mapped[str] = mapped_column(String(50), index=True)
    code: Mapped[str] = mapped_column(String(8))
    ttl_sec: Mapped[int] = mapped_column(Integer)