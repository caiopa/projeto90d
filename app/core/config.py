from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_path: str = "itens.db"
    use_memory_repository: bool = False

    aws_region: str = "us-east-2"
    s3_bucket_name: str = ""

    bedrock_model_id: str = ""

    # Configurações de LLM
    llm_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
