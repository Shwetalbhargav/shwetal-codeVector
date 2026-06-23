from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CodeVector Product Browser"
    database_url: str = "postgresql://postgres:postgres@localhost:5432/codevector_products"
    page_size_default: int = 50
    page_size_max: int = 100

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
