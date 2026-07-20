from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── App ───────────────────────────────────────────────────────────────────
    project_name: str = "MessageApp API"
    debug: bool = False
    api_v1_str: str = "/api/v1"

    # ── Frontend URL (used in email links) ────────────────────────────────────
    frontend_url: str = "http://localhost:5173"

    # ── Security ──────────────────────────────────────────────────────────────
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # ── Database ──────────────────────────────────────────────────────────────
    database_url: str

    # ── Redis ─────────────────────────────────────────────────────────────────
    redis_url: str = "redis://localhost:6379/0"

    # ── CORS ──────────────────────────────────────────────────────────────────
    cors_origins: list[str] = ["http://localhost:5173"]

    # ── Uploads (local fallback) ───────────────────────────────────────────────
    upload_dir: str = "uploads/avatars"
    max_avatar_size_mb: int = 5
    allowed_avatar_types: list[str] = ["image/jpeg", "image/png", "image/webp", "image/gif"]

    # ── Cloudinary ────────────────────────────────────────────────────────────
    cloudinary_cloud_name: str = "k2k009xd"
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    # ── Email (Mailtrap SMTP) ─────────────────────────────────────────────────
    mail_server: str = "sandbox.smtp.mailtrap.io"
    mail_port: int = 2525
    mail_username: str = ""
    mail_password: str = ""
    mail_from: str = "noreply@SecureChat.com"
    mail_from_name: str = "SecureChat"
    mail_starttls: bool = True
    mail_ssl_tls: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
