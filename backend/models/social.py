from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, UniqueConstraint
from models.mixins import Base, KSTTimestampMixin

class SocialAccount(Base, KSTTimestampMixin):
    __tablename__ = "social_accounts"
    provider: Mapped[str] = mapped_column(String(20))  # google/naver/kakao
    subject: Mapped[str] = mapped_column(String(255))  # provider 고유ID
    email: Mapped[str | None] = mapped_column(String(255))
    name: Mapped[str | None] = mapped_column(String(100))

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user = relationship("User", back_populates="socials")

    __table_args__ = (UniqueConstraint("provider", "subject", name="uq_provider_subject"),)