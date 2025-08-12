from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None
    phone: str | None
    terms_ok: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
