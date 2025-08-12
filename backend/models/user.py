from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Boolean
from models.mixins import Base, KSTTimestampMixin

class User(Base, KSTTimestampMixin):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str | None] = mapped_column(String(100))
    password_hash: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50))
    terms_ok: Mapped[bool] = mapped_column(Boolean, default=False)

    socials = relationship("SocialAccount", back_populates="user")