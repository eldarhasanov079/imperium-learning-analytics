from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_PREFIX: str = "/api"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5175"
    # Add DB or model paths if needed:
    DATABASE_URL: str = "sqlite:///./dev.db"
    MODELS_DIR: str = "../models"
    OLLAMA_HOST: str = "http://localhost:11434"  # if you use it

    class Config:
        env_file = ".env"

settings = Settings()
