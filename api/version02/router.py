from fastapi import APIRouter
from api.version02.endpoints import chatbot

v2_router = APIRouter(
    prefix="/v2"
)

v2_router.include_router(chatbot.router)