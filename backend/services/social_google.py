# from google.oauth2 import id_token
# from google.auth.transport import requests
# from app.core.config import settings

def verify_google_id_token(token: str) -> dict | None:
    return {"message": "[DEV] GOOGLE Login"}
    # try:
    #     info = id_token.verify_oauth2_token(token, requests.Request(), settings.GOOGLE_CLIENT_ID)
    #     # 반환 필드 예: sub, email, name, picture ...
    #     return info
    # except Exception:
    #     return None
