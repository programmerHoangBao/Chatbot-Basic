from fastapi import APIRouter
from configs import config
from schemas.chatbot.version02.chatbot_request import ChatbotRequest
from schemas.chatbot.version02.chatbot_response import ChatbotResponse
from services.version02.chatbot_service import Chatbot
from configs.config import ConfigGeneration, ConfigRewrite

router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"]
)

config_generation = ConfigGeneration()
config_rewrite = ConfigRewrite()
chatbot = Chatbot(
    llm_api_key=config_generation.llm_api_key, 
    llm_model=config_generation.llm_model,
    llm_rewrite_api_key=config_rewrite.llm_rewrite_api_key,
    llm_rewrite_model=config_rewrite.llm_rewrite_model,
    rewrite_max_output_tokens=config_rewrite.max_output_token,
    rewrite_temperature=config_rewrite.temperature,
    generation_max_output_tokens=config_generation.max_output_token,
    generation_temperature=config_generation.temperature
)
@router.post("/generate_answer")
def generate_answer(request: ChatbotRequest) -> ChatbotResponse:
    response = chatbot.chat(
        question=request.question,
        old_prompt=request.old_prompt,
        old_answer=request.old_answer
    )
    return response