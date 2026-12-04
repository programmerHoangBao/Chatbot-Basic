from google import genai
import time
from schemas.chatbot.version02.chatbot_response import ChatbotResponse, RewriteInfo
from schemas.chatbot.version02.chatbot_response import GenerateAnswerResponse
from .system_instruction import get_system_instruction, InstructionType

REWRITE_SYSTEM_INSTRUCTION = get_system_instruction(InstructionType.REWRITE)
GENERATION_SYSTEM_INSTRUCTION = get_system_instruction(InstructionType.GENERATION)

class Chatbot:
    def __init__(
        self,
        llm_api_key: str,
        llm_model: str,
        llm_rewrite_api_key: str,
        llm_rewrite_model: str,
        rewrite_max_output_tokens: int = 1024,
        rewrite_temperature: float = 0.3,
        generation_max_output_tokens: int = 1024,
        generation_temperature: float = 0.3
    ):
        self.llm_api_key = llm_api_key
        self.llm_model = llm_model
        self.llm_rewrite_api_key = llm_rewrite_api_key
        self.llm_rewrite_model = llm_rewrite_model
        self.rewrite_max_output_tokens = rewrite_max_output_tokens
        self.rewrite_temperature = rewrite_temperature
        self.generation_max_output_tokens = generation_max_output_tokens
        self.generation_temperature = generation_temperature
        if not self.llm_api_key:
            raise ValueError("llm_api_key is required")
        self.client_generation = genai.Client(api_key=self.llm_api_key)
        if not self.llm_rewrite_api_key:
            raise ValueError("llm_rewrite_api_key is required")
        self.client_rewrite = genai.Client(api_key=self.llm_rewrite_api_key)
    
    def _rewrite_context(
            self, question: str, 
            old_prompt: str, 
            old_answer: str
        ) -> RewriteInfo:
        rewrite_input = f"""
            PREVIOUS REWRITTEN CONTEXT:   
            {old_prompt}    
            PREVIOUS ASSISTANT ANSWER:    
            {old_answer}
            LATEST USER MESSAGE:
            {question}
        """
        interaction = self.client_rewrite.interactions.create(
            model=self.llm_rewrite_model,
            input=rewrite_input,
            system_instruction=REWRITE_SYSTEM_INSTRUCTION,
            generation_config={
                "max_output_tokens": self.rewrite_max_output_tokens,
                "temperature": self.rewrite_temperature
            }
        )
        rewrite_info = RewriteInfo(
            old_prompt=old_prompt,
            old_answer=old_answer,
            new_question=question,
            new_prompt=interaction.output_text,
            total_tokens=interaction.usage.total_tokens
        )
        return rewrite_info

    def _generate_answer(
        self,
        prompt: str
    )->GenerateAnswerResponse:
        if prompt is None or prompt.strip() == "":
            raise ValueError("prompt is required")
        interaction = self.client_generation.interactions.create(
            model=self.llm_model,
            input=prompt,
            system_instruction=GENERATION_SYSTEM_INSTRUCTION,
            generation_config={
                "max_output_tokens": self.generation_max_output_tokens,
                "temperature": self.generation_temperature
            }
        )

        return GenerateAnswerResponse(
            prompt=prompt,
            answer=interaction.output_text,
            total_tokens=interaction.usage.total_tokens
        )
        
    def chat(
        self,
        question: str,
        old_prompt: str = None,
        old_answer: str = None,
    ):
        start_time = time.perf_counter()
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        question = question.strip()

        rewrite_info = None

        if old_prompt and old_answer:
            rewrite_info = self._rewrite_context(
                question=question,
                old_prompt=old_prompt,
                old_answer=old_answer
            )
            current_prompt = rewrite_info.new_prompt
        else:
            current_prompt = question

        generate_answer_response = self._generate_answer(
            prompt=current_prompt
        )

        return ChatbotResponse(
            rewrite_info=rewrite_info,
            generate_answer_response=generate_answer_response,
            runtime=time.perf_counter() - start_time,
            total_tokens=(
                (rewrite_info.total_tokens if rewrite_info else 0)
                + generate_answer_response.total_tokens
            )
        )
        
        
        
