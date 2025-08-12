from pydantic import BaseModel, EmailStr, Field

class OTPRequest(BaseModel):
    phone: str

class OTPVerify(BaseModel):
    phone: str
    code: str = Field(min_length=4, max_length=8)

class TermsAccept(BaseModel):
    service: bool
    privacy: bool

class SelectType(BaseModel):
    user_type: str  # BLOGGER or USER

class Register(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str | None = None

class Login(BaseModel):
    email: EmailStr
    password: str

class SocialLogin(BaseModel):
    token: str
    token_type: str = "id_token"  # google id_token, naver/kakao access_token
