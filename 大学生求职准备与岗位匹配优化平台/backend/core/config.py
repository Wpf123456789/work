from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "大学生求职准备与岗位匹配优化平台"
    app_version: str = "1.0.0"
    debug: bool = True
    
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4"
    openai_temperature: float = 0.7
    
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_resumes: str = "user_resumes"
    qdrant_collection_jobs: str = "job_postings"
    
    database_url: str = "sqlite:///./job_platform.db"
    
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    
    max_token_per_request: int = 4000
    request_timeout: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
