import httpx

async def fetch_naver_userinfo(access_token: str) -> dict | None:
    return {"message": "[DEV] NAVER Login"}
    # headers = {"Authorization": f"Bearer {access_token}"}
    # async with httpx.AsyncClient(timeout=5) as client:
    #     r = await client.get("https://openapi.naver.com/v1/nid/me", headers=headers)
    # if r.status_code != 200:
    #     return None
    # res = r.json().get("response")
    # if not res:
    #     return None
    # # id, email, name ...
    # return {"sub": res.get("id"), "email": res.get("email"), "name": res.get("name")}
