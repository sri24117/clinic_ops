from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta

from fastapi import Header, HTTPException

from .database import connect


SESSION_TTL_HOURS = 12
_sessions: dict[str, datetime] = {}


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False
    actual = hash_password(password, salt).split("$", 1)[1]
    return hmac.compare_digest(actual, expected)


def ensure_admin_password() -> None:
    with connect() as conn:
        row = conn.execute("SELECT value FROM app_settings WHERE key = 'admin_password_hash'").fetchone()
        if row:
            return
        default_password = os.getenv("JYUTRIX_ADMIN_PASSWORD", "jyutrix-admin")
        conn.execute(
            "INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, datetime('now'))",
            ("admin_password_hash", hash_password(default_password)),
        )
        conn.commit()


def authenticate(password: str) -> str:
    ensure_admin_password()
    with connect() as conn:
        row = conn.execute("SELECT value FROM app_settings WHERE key = 'admin_password_hash'").fetchone()
    if not row or not verify_password(password, row["value"]):
        raise HTTPException(status_code=401, detail="Invalid password")
    token = secrets.token_urlsafe(32)
    _sessions[token] = datetime.now() + timedelta(hours=SESSION_TTL_HOURS)
    return token


def change_admin_password(current_password: str, new_password: str) -> None:
    authenticate(current_password)
    with connect() as conn:
        conn.execute(
            "UPDATE app_settings SET value = ?, updated_at = datetime('now') WHERE key = 'admin_password_hash'",
            (hash_password(new_password),),
        )
        conn.commit()


def revoke_token(token: str) -> None:
    _sessions.pop(token, None)


def require_auth(authorization: str = Header(default="")) -> None:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing auth token")
    token = authorization.removeprefix("Bearer ").strip()
    expires_at = _sessions.get(token)
    if not expires_at or expires_at < datetime.now():
        _sessions.pop(token, None)
        raise HTTPException(status_code=401, detail="Invalid or expired auth token")
