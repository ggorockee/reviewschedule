from core.messages import MESSAGES

def ok(data=None, code="OK"):
    return {"ok": True, "code": code, "message": MESSAGES.get(code, "OK"), "data": data}