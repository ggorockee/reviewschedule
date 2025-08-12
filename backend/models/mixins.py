from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime
from core.time import now_kst
from datetime import datetime

class Base(DeclarativeBase):
    pass

class KSTTimestampMixin:
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime]= mapped_column(DateTime(timezone=True), default=now_kst, nullable=False)
    updated_at: Mapped[datetime]= mapped_column(DateTime(timezone=True), default=now_kst, onupdate=now_kst, nullable=False)