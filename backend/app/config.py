"""Environment-driven configuration for ACCESSMATE AI backend."""

from __future__ import annotations

import os
import secrets
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")


def _parse_csv(value: str | None, default: list[str]) -> list[str]:
    if not value:
        return default
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items or default


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str = field(default_factory=lambda: os.getenv("APP_ENV", "development"))
    app_name: str = field(default_factory=lambda: os.getenv("APP_NAME", "ACCESSMATE AI"))
    api_prefix: str = field(default_factory=lambda: os.getenv("API_PREFIX", "/api"))
    cors_origins: list[str] = field(
        default_factory=lambda: _parse_csv(
            os.getenv("CORS_ORIGINS"),
            ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
        )
    )

    # Security — never hardcode secrets in production
    jwt_secret: str = field(
        default_factory=lambda: os.getenv("JWT_SECRET") or _ephemeral_dev_secret()
    )
    jwt_algorithm: str = field(default_factory=lambda: os.getenv("JWT_ALGORITHM", "HS256"))
    jwt_expire_minutes: int = field(
        default_factory=lambda: int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))
    )
    cookie_secure: bool = field(default_factory=lambda: _parse_bool(os.getenv("COOKIE_SECURE"), False))

    # Optional bootstrap admin (only created when BOTH env vars are explicitly provided)
    bootstrap_admin_email: str = field(default_factory=lambda: os.getenv("BOOTSTRAP_ADMIN_EMAIL", "").strip())
    bootstrap_admin_password: str = field(default_factory=lambda: os.getenv("BOOTSTRAP_ADMIN_PASSWORD", ""))
    bootstrap_admin_name: str = field(
        default_factory=lambda: os.getenv("BOOTSTRAP_ADMIN_NAME", "System Administrator").strip()
    )

    # Database
    database_mode: str = field(
        default_factory=lambda: os.getenv("DATABASE_MODE", "sqlite").strip().lower()
    )
    mongodb_uri: str = field(default_factory=lambda: os.getenv("MONGODB_URI", "").strip())
    mongodb_db_name: str = field(default_factory=lambda: os.getenv("MONGODB_DB_NAME", "accessmate_ai").strip())
    sqlite_db_path: Path = field(default_factory=lambda: _default_sqlite_path())

    # Private document storage
    storage_provider: str = field(default_factory=lambda: os.getenv("STORAGE_PROVIDER", "local").strip().lower())
    local_storage_dir: Path = field(default_factory=lambda: _default_storage_dir())
    max_upload_mb: int = field(default_factory=lambda: int(os.getenv("MAX_UPLOAD_MB", "10")))

    # AI / LLM provider adapter
    llm_provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "none").strip().lower())
    llm_api_key: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", "").strip())
    llm_model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "").strip())
    llm_base_url: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", "").strip())

    # BHASHINI speech/translation adapter
    bhashini_api_key: str = field(default_factory=lambda: os.getenv("BHASHINI_API_KEY", "").strip())
    bhashini_user_id: str = field(default_factory=lambda: os.getenv("BHASHINI_USER_ID", "").strip())
    bhashini_pipeline_url: str = field(
        default_factory=lambda: os.getenv(
            "BHASHINI_PIPELINE_URL",
            "https://dhruva-api.bhashini.gov.in/services/inference/pipeline",
        ).strip()
    )

    # Optional Whisper fallback
    whisper_provider: str = field(default_factory=lambda: os.getenv("WHISPER_PROVIDER", "none").strip().lower())
    whisper_model_path: str = field(default_factory=lambda: os.getenv("WHISPER_MODEL_PATH", "").strip())

    # OCR
    tesseract_cmd: str = field(default_factory=lambda: os.getenv("TESSERACT_CMD", "").strip())
    ocr_languages: str = field(default_factory=lambda: os.getenv("OCR_LANGUAGES", "eng+tam+hin").strip())

    # Rate limiting
    rate_limit_per_minute: int = field(default_factory=lambda: int(os.getenv("RATE_LIMIT_PER_MINUTE", "120")))
    auth_rate_limit_per_minute: int = field(
        default_factory=lambda: int(os.getenv("AUTH_RATE_LIMIT_PER_MINUTE", "30"))
    )

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"


def _default_sqlite_path() -> Path:
    explicit = os.getenv("SQLITE_DB_PATH")
    if explicit:
        return _resolve_path(explicit)
    if os.getenv("VERCEL"):
        return Path(tempfile.gettempdir()) / "accessmate_ai" / "accessmate.db"
    return _resolve_path("data/accessmate.db")


def _default_storage_dir() -> Path:
    explicit = os.getenv("LOCAL_STORAGE_DIR")
    if explicit:
        return _resolve_path(explicit)
    if os.getenv("VERCEL"):
        return Path(tempfile.gettempdir()) / "accessmate_ai" / "private_uploads"
    return _resolve_path("data/private_uploads")


def _resolve_path(raw: str) -> Path:
    p = Path(raw)
    if p.is_absolute():
        return p
    # If prefixed with "backend/", resolve relative to repo root
    if raw.replace("\\", "/").startswith("backend/"):
        return BASE_DIR.parent / raw
    return BASE_DIR / raw


def _ephemeral_dev_secret() -> str:
    env = os.getenv("APP_ENV", "development").lower()
    on_vercel = bool(os.getenv("VERCEL"))
    if env == "production" and not on_vercel:
        raise RuntimeError("JWT_SECRET environment variable must be set in production.")
    # On Vercel without JWT_SECRET set, use an ephemeral per-instance secret in /tmp
    # (Users should set JWT_SECRET in Vercel Environment Variables for persistent sessions!)
    secret_file = (
        Path(tempfile.gettempdir()) / "accessmate_ai" / ".ephemeral_jwt_secret"
        if on_vercel
        else (BASE_DIR / "data" / ".dev_jwt_secret")
    )
    try:
        secret_file.parent.mkdir(parents=True, exist_ok=True)
        if secret_file.exists():
            content = secret_file.read_text(encoding="utf-8").strip()
            if len(content) >= 32:
                return content
        generated = secrets.token_urlsafe(48)
        secret_file.write_text(generated, encoding="utf-8")
        return generated
    except OSError:
        return secrets.token_urlsafe(48)


settings = Settings()
