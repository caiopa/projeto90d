from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_path: str = "itens.db"
    use_memory_repository: bool = False

    aws_region: str = "us-east-2"
    s3_bucket_name: str = ""

    bedrock_model_id: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
