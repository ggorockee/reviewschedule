from pydantic_settings import BaseSettings
from pydantic import Field
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    API_PREFIX: str = "/v1"
    PROJECT_NAME: str = "reviewschedule"

    JWT_SECRET_KEY: str = Field(default="dev-secret-change-me", env="JWT_SECRET_KEY")
    JWT_ALG: str = "HS256"
    ACCESS_TOKEN_EX: int = 60 * 30        # 30m
    REFRESH_TOKEN_EX: int = 60 * 60 * 24 * 14  # 14d
    REG_TOKEN_EX: int = 60 * 30  

    POSTGRES_USER: str = os.getenv(
        "POSTGRES_USER",
        "default_user",
    )
    POSTGRES_PASSWORD: str = os.getenv(
        "POSTGRES_PASSWORD",
        "default_password",
    )
    POSTGRES_SERVER: str = os.getenv(
        "POSTGRES_SERVER",
        "localhost",
    )
    POSTGRES_PORT: str = os.getenv(
        "POSTGRES_PORT",
        "5432",
    )
    POSTGRES_DB: str = os.getenv(
        "POSTGRES_DB",
        "app",
    )
    DATABASE_URL: str = (
        f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_SERVER}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )

    TIMEZONE: str = os.getenv("TIMEZONE", "Asia/Seoul")
    ADMIN_KEY: str = os.getenv("ADMIN_KEY", "default_admin_key")

    # OTP
    OTP_TTL_SEC: int = 60 * 5
    OTP_LEN: int = 6
    OTP_RESEND_SEC: int = 30

    # Social
    GOOGLE_CLIENT_ID: str  = os.getenv("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_ID")
    NAVER_CLIENT_ID: str  = os.getenv("NAVER_CLIENT_ID", "NAVER_CLIENT_ID")
    KAKAO_REST_API_KEY: str = os.getenv("KAKAO_REST_API_KEY", "KAKAO_REST_API_KEY")
    NAVER_CLIENT_SECRET: str = os.getenv("NAVER_CLIENT_SECRET", "NAVER_CLIENT_SECRET")

    REQUIRE_PHONE_ON_SOCIAL_SIGNUP: bool = False

    class Config:
        case_sensitive = True

settings = Settings()