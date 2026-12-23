from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./adg_qms.db"
    cors_origins: str = "http://localhost:3000"
    organization_name: str = "AD Graphics & Company"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
