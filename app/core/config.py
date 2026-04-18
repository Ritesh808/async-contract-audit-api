from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "SAPL Compliance Audit"
    APP_VERSION: str = "1.0.0"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_TEXT_MODEL: str = "llama3.2:3b"
    OLLAMA_VISION_MODEL: str = "llava:7b"
    MAX_FILE_SIZE_MB: int = 20

    class Config:
        env_file = ".env"

settings = Settings()