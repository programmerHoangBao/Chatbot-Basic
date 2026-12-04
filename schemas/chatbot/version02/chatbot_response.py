from typing import Optional
from pydantic import BaseModel

class RewriteInfo(BaseModel):
    old_prompt: Optional[str] = None
    old_answer: Optional[str] = None
    new_question: Optional[str] = None
    new_prompt: Optional[str] = None
    total_tokens: Optional[int] = 0
    
class GenerateAnswerResponse(BaseModel):
    prompt: str
    answer: str
    total_tokens: int

class ChatbotResponse(BaseModel):
    rewrite_info: Optional[RewriteInfo] = None
    generate_answer_response: Optional[GenerateAnswerResponse] = None
    runtime: Optional[float] = 0.0
    total_tokens: Optional[int] = (
        (rewrite_info.total_tokens if rewrite_info else 0)
        + (
            generate_answer_response.total_tokens
            if generate_answer_response
            else 0
        )
    )