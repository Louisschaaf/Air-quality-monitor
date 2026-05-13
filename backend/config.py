from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openaq_api_key: str
    openaq_base_url: str = "https://api.openaq.org/v3"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
