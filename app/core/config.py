from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application Configuration
    app_name: str = "Gopedia Synapse"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    
    # Database Configuration
    db_host: str
    db_port: int = 5432
    db_name: str
    db_user: str
    db_password: str
    db_sslmode: str = "prefer"
    
    # Outline API Configuration
    outline_subdomain: str
    outline_domain: str
    outline_api_token: str
    outline_collection_id: str
    
    # GitHub Configuration
    github_token: str
    github_owner: str
    github_repo: str
    
    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}?sslmode={self.db_sslmode}"
    
    @property
    def outline_base_url(self) -> str:
        return f"https://{self.outline_subdomain}.{self.outline_domain}/api"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
