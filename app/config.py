from pathlib import Path
import os

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    def load_dotenv(*_args, **_kwargs) -> bool:
        return False


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    llm_backend: str = os.getenv("LLM_BACKEND", "openai")
    llm_model: str = os.getenv("LLM_MODEL", "qwen/qwen3-1.7b")
    llm_api_key: str = os.getenv("LLM_API_KEY", os.getenv("XAI_API_KEY", ""))
    llm_base_url: str = os.getenv("LLM_BASE_URL", "http://10.219.112.139:1234/v1")
    database_path: Path = BASE_DIR / os.getenv("DATABASE_PATH", "data/university.db")


settings = Settings()
