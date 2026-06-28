"""Real authentication module using HMAC-signed tokens (no external deps).

Usage
-----
    # In main.py:
    from .auth import router as auth_router
    app.include_router(auth_router)

Endpoints
---------
    POST /api/auth/login   — authenticate user, return JWT-like token
    GET  /api/auth/verify  — verify a token (used by frontend on reload)
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Simple secret — in production this would come from an env var or vault
# ---------------------------------------------------------------------------
_SECRET = b"tcia-platform-secret-key-2026-change-in-production"
_TOKEN_TTL = 86400 * 7  # 7 days

# ---------------------------------------------------------------------------
# Hard-coded users (single-user for this course project)
# In a real deployment this would be a DB table.
# ---------------------------------------------------------------------------
_USERS: dict[str, str] = {
    "admin": "123456",
}


def _make_token(username: str) -> str:
    """Create an HMAC-SHA256 signed token with expiry."""
    payload = {
        "username": username,
        "iat": int(time.time()),
        "exp": int(time.time()) + _TOKEN_TTL,
    }
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=").decode()
    sig = hmac.new(_SECRET, body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def _verify_token(token: str) -> dict[str, Any] | None:
    """Verify a token and return its payload, or None on failure."""
    parts = token.split(".")
    if len(parts) != 2:
        return None
    body_b64, sig = parts
    expected_sig = hmac.new(_SECRET, body_b64.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        return None
    try:
        # add padding if needed
        padded = body_b64 + "=" * (4 - len(body_b64) % 4) if len(body_b64) % 4 else body_b64
        payload: dict[str, Any] = json.loads(base64.urlsafe_b64decode(padded))
    except Exception:
        return None
    if payload.get("exp", 0) < time.time():
        return None
    return payload


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    username: str
    message: str


class VerifyResponse(BaseModel):
    valid: bool
    username: str | None = None


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest):
    """Authenticate user and return a signed token."""
    expected = _USERS.get(body.username)
    if expected is None or body.password != expected:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = _make_token(body.username)
    return LoginResponse(
        token=token,
        username=body.username,
        message="登录成功",
    )


@router.get("/verify", response_model=VerifyResponse)
def verify_token(authorization: str = Header("")):
    """Verify a token.  Pass as ``Authorization: Bearer <token>``."""
    token = authorization.removeprefix("Bearer ").strip()
    payload = _verify_token(token)
    if payload is None:
        return VerifyResponse(valid=False)
    return VerifyResponse(valid=True, username=payload.get("username", "unknown"))
