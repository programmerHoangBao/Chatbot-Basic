import os
import logging
from dataclasses import dataclass
from dotenv import load_dotenv

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

ENV_PATH = ".env"
def load_env():
    if os.path.exists(ENV_PATH):
        load_dotenv(dotenv_path=ENV_PATH)
    else:
        logging.error(f"{ENV_PATH} not found!")

@dataclass
class ConfigGeneration:
    load_env()
    llm_api_key: str = os.getenv("LLM_API_KEY")
    llm_model: str = os.getenv("LLM_MODEL")
    max_output_token: int = 2048
    temperature: float = 0.3
    
@dataclass
class ConfigRewrite:
    load_env()
    llm_rewrite_api_key: str = os.getenv("LLM_REWRITE_API_KEY")
    llm_rewrite_model: str = os.getenv("LLM_REWRITE_MODEL")
    max_output_token: int = 1024
    temperature: float = 0.7