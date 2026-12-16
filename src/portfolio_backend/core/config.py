from pydantic import EmailStr, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SUPER_ADMIN_EMAIL: EmailStr
    SUPER_ADMIN_PASSWORD: SecretStr
    ACCESS_KEY_ID: SecretStr | None = None
    SECRET_ACCESS_KEY: SecretStr | None = None
    S3_BUCKET_NAME: str
    S3_REGION: str
    S3_ENDPOINT_URL: str | None = None
    MAX_UPLOAD_SIZE_BYTES: int = 10 * 1024 * 1024
    MAX_PDF_PAGES: int = 200
    MAX_IMAGE_PIXELS: int = 50_000_000
    S3_PRESIGNED_URL_EXPIRY: int = 300
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
