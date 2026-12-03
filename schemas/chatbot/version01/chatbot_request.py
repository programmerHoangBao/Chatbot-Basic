from pydantic import BaseModel, Field
from typing import Optional

class ChatbotRequest(BaseModel):
    input_text: str
    previous_interaction_id: Optional[str] = None