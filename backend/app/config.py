from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    DEEPSEEK_API_KEY: str
    SECRET_KEY: str

    TWITTER_API_KEY: str
    TWITTER_API_SECRET: str
    TWITTER_ACCESS_TOKEN: str
    TWITTER_ACCESS_TOKEN_SECRET: str
    
    SLACK_WEBHOOK_URL: str = ""  # Optional Slack webhook URL
    DRY_RUN: str = "false"  # Set to "true" to disable actual posting

    class Config:
        env_file = ".env"

settings = Settings()
