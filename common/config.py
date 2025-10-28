from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    env: str = Field("development", alias="ENV")

    database_url: str = Field(..., alias="DATABASE_URL")
    redis_url: str = Field(..., alias="REDIS_URL")

    celery_broker_url: str = Field(..., alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(..., alias="CELERY_RESULT_BACKEND")

    s3_endpoint_url: str = Field(..., alias="S3_ENDPOINT_URL")
    s3_access_key_id: str = Field(..., alias="S3_ACCESS_KEY_ID")
    s3_secret_access_key: str = Field(..., alias="S3_SECRET_ACCESS_KEY")
    s3_bucket: str = Field(..., alias="S3_BUCKET")
    aws_default_region: str = Field("us-east-1", alias="AWS_DEFAULT_REGION")

    api_host: str = Field("0.0.0.0", alias="API_HOST")
    api_port: int = Field(8000, alias="API_PORT")

    openai_api_key: str | None = Field(None, alias="OPENAI_API_KEY")
    whisper_model: str = Field("tiny", alias="WHISPER_MODEL")
    summarizer_provider: str = Field("heuristic", alias="SUMMARIZER_PROVIDER")

    log_level: str = Field("INFO", alias="LOG_LEVEL")
    allow_local_files: bool = Field(True, alias="ALLOW_LOCAL_FILES")

    minio_root_user: str = Field("minio", alias="MINIO_ROOT_USER")
    minio_root_password: str = Field("minio123", alias="MINIO_ROOT_PASSWORD")

    data_dir: str = Field("/data", alias="DATA_DIR")

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()
