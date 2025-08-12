import httpx

async def fetch_kakao_userinfo(access_token: str) -> dict | None:
    return {"message": "[DEV] KAKAO Login"}
    # headers = {"Authorization": f"Bearer {access_token}"}
    # async with httpx.AsyncClient(timeout=5) as client:
    #     r = await client.get("https://kapi.kakao.com/v2/user/me", headers=headers)
    # if r.status_code != 200:
    #     return None
    # j = r.json()
    # kakao_account = j.get("kakao_account", {})
    # profile = kakao_account.get("profile", {})
    # return {
    #     "sub": str(j.get("id")),
    #     "email": kakao_account.get("email"),
    #     "name": profile.get("nickname"),
    # }
