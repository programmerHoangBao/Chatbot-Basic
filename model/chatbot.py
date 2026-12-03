from google import genai
import time
from .response import Response

class Chatbot:
    def __init__(
        self,
        llm_api_key: str,
        llm_model: str
    ):
        self.llm_api_key = llm_api_key
        self.llm_model = llm_model
        if not self.llm_api_key:
            raise ValueError("llm_api_key is required")
        self.client = genai.Client(api_key=self.llm_api_key)
    
    def generate_answer(
        self,
        input_text: str,
        previous_interaction_id: str | None = None,
        max_output_tokens: int = 1024,
        temperature: float = 0.3
    )->Response:
        start = time.perf_counter()
        interaction = self.client.interactions.create(
            model=self.llm_model,
            input=input_text,
            previous_interaction_id=(
                previous_interaction_id
            ),
            generation_config={
                "max_output_tokens": max_output_tokens,
                "temperature": temperature
            }
        )
        runtime = time.perf_counter() - start

        usage = interaction.usage

        return Response(
            input_text=input_text,
            output_text=interaction.output_text,
            input_tokens=usage.total_input_tokens,
            output_tokens=usage.total_output_tokens,
            runtime=runtime,
            interaction_id=interaction.id
        )
        
        
