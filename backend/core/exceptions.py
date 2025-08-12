from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException
from core.messages import MESSAGES


class AppError(HTTPException):
    def __init__(self, status_code: int, code: str):
        super().__init__(status_code=status_code, detail={"code": code})

async def app_error_handler(request: Request, exc: AppError):
    code = exc.detail.get("code", "OOPS")
    return JSONResponse(status_code=exc.status_code, content={"ok": False, "code": code, "message": MESSAGES.get(code, "OOPS")})

async def http_error_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={
        "ok": False, 
        "code": "OOPS", 
        "message": MESSAGES["OOPS"],
        })

async def validation_error_handler(request: Request, exc: RequestValidationError):
    # ✅ status_code가 없으므로 우리가 지정(보통 422)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
             "ok": False, 
             "code": "OOPS", 
             "message": MESSAGES["OOPS"],
        })
    