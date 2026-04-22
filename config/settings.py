# settings.py
import os

class Settings:
    # Dummy settings for now
    ENV: str = os.getenv("ENV", "development")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")

settings = Settings()
