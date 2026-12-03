from typing import Optional
from pydantic import BaseModel

class ChatbotResponse(BaseModel):
    input_text: str
    output_text: str
    input_tokens: int
    output_tokens: int
    runtime: float
    interaction_id: Optional[str] = None
        
    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens
    
    def __str__(self):
        return (
            f"Response(\n"
            f"  input_text={self.input_text}\n"
            f"  output_text={self.output_text}\n"
            f"  input_tokens={self.input_tokens}\n"
            f"  output_tokens={self.output_tokens}\n"
            f"  total_tokens={self.total_tokens}\n"
            f"  interaction_id={self.interaction_id}\n"
            f"  runtime={self.runtime}"
        )