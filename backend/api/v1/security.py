from fastapi.security import HTTPBearer

bearer = HTTPBearer(
    auto_error=False,
    description="토큰을 Bearer로 넣어주세요."
)
