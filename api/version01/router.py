from fastapi import APIRouter
from api.version01.endpoints import chatbot

v1_router = APIRouter(
    prefix="/v1"
)

v1_router.include_router(chatbot.router)