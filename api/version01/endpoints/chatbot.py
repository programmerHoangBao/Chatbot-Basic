from fastapi import APIRouter
from schemas.chatbot.version01.chatbot_request import ChatbotRequest
from schemas.chatbot.version01.chatbot_response import ChatbotResponse
from services.version01.chatbot_service import Chatbot
from configs.config import ConfigGeneration

router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"]
)

config = ConfigGeneration()

@router.post("/generate_answer")
def generate_answer(request: ChatbotRequest) -> ChatbotResponse:
    chatbot = Chatbot(llm_api_key=config.llm_api_key, llm_model=config.llm_model)
    response = chatbot.generate_answer(
        input_text=request.input_text,
        previous_interaction_id=request.previous_interaction_id,
        max_output_tokens=config.max_output_token,
        temperature=config.temperature
    )
    return response