from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./resumes.db"
    upload_dir: str = "./uploads"
    vector_db_dir: str = "./vector_db"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Ollama Configuration
    ollama_base_url: str = "http://localhost:11434"
    # ollama_base_url: str = "https://unteamed-coercive-mae.ngrok-free.dev"
    ollama_model: str = "llama3.2"  # Can be changed to llama2, mistral, etc.
    
    # JSearch RapidAPI Configuration
    jsearch_api_url: str = "https://jsearch.p.rapidapi.com/search"
    jsearch_api_key: str = "c1d27bfdeemsh586e776c6153c3bp1e383ejsna126a803d385"
    jsearch_api_host: str = "jsearch.p.rapidapi.com"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()
