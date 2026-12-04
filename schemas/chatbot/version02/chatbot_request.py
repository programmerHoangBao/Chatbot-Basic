from pydantic import BaseModel, Field
from typing import Optional

class ChatbotRequest(BaseModel):
    question: str
    old_prompt: Optional[str] = None
    old_answer: Optional[str] = None