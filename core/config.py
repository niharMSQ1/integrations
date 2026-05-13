"""Centralised settings loaded from environment variables (.env)."""

from __future__ import annotations

import os
from functools import lru_cache
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()


class Settings:
    DB_NAME: str = os.getenv("DB_NAME", "stakflo_evidence_rewamp")
    DB_USER: str = os.getenv("DB_USER", "stakflo")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: str = os.getenv("DB_PORT", "5432")

    # Fernet key used to encrypt secret fields (e.g. Jenkins api_token) inside
    # tool_integrations.configuration_data. Must be a url-safe base64-encoded
    # 32-byte key. Generate one with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
    ENCRYPTION_KEY: str = os.getenv("ENCRYPTION_KEY", "")

    # Outbound HTTP defaults
    HTTP_TIMEOUT_SECONDS: float = float(os.getenv("HTTP_TIMEOUT_SECONDS", "15"))

    @property
    def sqlalchemy_url(self) -> str:
        # User and password must be URL-encoded so that special characters
        # (notably '@', ':', '/', '%', '#') are not interpreted as URL syntax
        # by SQLAlchemy's connection string parser.
        user = quote_plus(self.DB_USER)
        password = quote_plus(self.DB_PASSWORD)
        return (
            f"postgresql+psycopg2://{user}:{password}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
