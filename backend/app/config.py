from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_PREFIX: str = "/api"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5175"
    
    # Database (Neon PostgreSQL)
    # Set this in .env file for security
    DATABASE_URL: str = "postgresql://neondb_owner:npg_xiLjwcn3k5UJ@ep-wispy-water-ab8uqcbi-pooler.eu-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    
    # Firebase Admin (for token verification)
    FIREBASE_PROJECT_ID: str = "learning-analytics-2ad64"
    # You can add FIREBASE_CREDENTIALS_PATH if you download service account JSON
    
    MODELS_DIR: str = "../models"
    OLLAMA_HOST: str = "http://localhost:11434"  # if you use it

    class Config:
        env_file = ".env"

settings = Settings()
