class Response:
    def __init__(
        self,
        input_text: str,
        output_text: str,
        input_tokens: int,
        output_tokens: int,
        runtime: float,
        interaction_id: str = None
    ):
        self.input_text = input_text
        self.output_text = output_text
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.runtime = runtime
        self.interaction_id = interaction_id
        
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
    