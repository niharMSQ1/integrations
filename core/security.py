"""Symmetric encryption helpers for secret fields stored in JSON columns.

We use Fernet (AES-128-CBC + HMAC) so ciphertexts are URL-safe strings that
embed their own integrity check. Secret fields are persisted as JSON objects
of the form ``{"ciphertext": "<token>"}`` so we can distinguish them from
plaintext values when reading older rows.
"""

from __future__ import annotations

from typing import Any

from cryptography.fernet import Fernet, InvalidToken

from .config import get_settings


def _get_fernet() -> Fernet:
    key = get_settings().ENCRYPTION_KEY
    if not key:
        raise RuntimeError(
            "ENCRYPTION_KEY is not set. Generate one with "
            "`python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\"` "
            "and add it to your .env file."
        )
    return Fernet(key.encode())


def encrypt_secret(plaintext: str) -> dict[str, str]:
    """Encrypt a string and return a JSON-serialisable envelope."""
    token = _get_fernet().encrypt(plaintext.encode("utf-8")).decode("utf-8")
    return {"ciphertext": token}


def decrypt_secret(value: Any) -> str:
    """Decrypt either an envelope dict or a raw ciphertext string."""
    if isinstance(value, dict) and "ciphertext" in value:
        token = value["ciphertext"]
    elif isinstance(value, str):
        token = value
    else:
        raise ValueError("Unsupported secret value; expected envelope dict or string.")

    try:
        return _get_fernet().decrypt(token.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Failed to decrypt secret (invalid token or key).") from exc


def is_encrypted_envelope(value: Any) -> bool:
    return isinstance(value, dict) and set(value.keys()) == {"ciphertext"}
