from fastapi import APIRouter
from .auth import router as auth
from .users import router as users

api_router = APIRouter()
api_router.include_router(auth)
api_router.include_router(users)