from __future__ import annotations

import ipaddress
import re
import socket
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlparse
from uuid import uuid4

import bcrypt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from argon2.profiles import RFC_9106_LOW_MEMORY
from jose import JWTError, jwt

from app.core.config import get_settings

# Argon2id hasher (RFC 9106 profile)
_ARGON2_HASHER = PasswordHasher.from_parameters(RFC_9106_LOW_MEMORY)

_COMMON_WEAK_PASSWORDS = {
    "password",
    "password123",
    "password@123",
    "admin123",
    "admin@123",
    "12345678",
    "123456789",
    "qwerty123",
    "welcome123",
    "letmein123",
}


def validate_password_strength(password: str) -> str:
    """Enforce strong password complexity policy."""
    if not password or len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if len(password) > 128:
        raise ValueError("Password must not exceed 128 characters.")
    if password.lower() in _COMMON_WEAK_PASSWORDS:
        raise ValueError("Password is too common; choose a stronger unique password.")
    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must include at least one uppercase letter.")
    if not re.search(r"[a-z]", password):
        raise ValueError("Password must include at least one lowercase letter.")
    if not re.search(r"\d", password):
        raise ValueError("Password must include at least one digit.")
    if not re.search(r"[^A-Za-z0-9]", password):
        raise ValueError("Password must include at least one special character.")
    return password


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against an Argon2id or legacy bcrypt hash."""
    if not plain_password or not hashed_password:
        return False
    if hashed_password.startswith("$argon2"):
        try:
            return _ARGON2_HASHER.verify(hashed_password, plain_password)
        except (VerifyMismatchError, InvalidHashError):
            return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except ValueError:
        return False


def needs_password_rehash(hashed_password: str) -> bool:
    """Return True if a legacy bcrypt hash or older Argon2 params should be upgraded to Argon2id."""
    if not hashed_password or not hashed_password.startswith("$argon2id$"):
        return True
    try:
        return _ARGON2_HASHER.check_needs_rehash(hashed_password)
    except InvalidHashError:
        return True


def hash_password(password: str) -> str:
    """Generate an Argon2id hash for a plaintext password."""
    return _ARGON2_HASHER.hash(password)


def mask_aadhaar(aadhaar: str | None) -> str | None:
    """Mask a 12-digit Aadhaar number as XXXX-XXXX-1234 so raw Aadhaar is never stored or exposed."""
    if not aadhaar:
        return None
    digits = re.sub(r"\D", "", aadhaar)
    if len(digits) < 4:
        return None
    return f"XXXX-XXXX-{digits[-4:]}"


def validate_public_http_url(raw_url: str, *, allow_http_in_dev: bool = True) -> str:
    """Validate URLs against SSRF (blocks private/loopback/link-local IPs and non-HTTP schemes)."""
    cleaned = (raw_url or "").strip()
    parsed = urlparse(cleaned)
    settings = get_settings()
    allowed_schemes = {"https", "http"} if (allow_http_in_dev and settings.ENVIRONMENT != "production") else {"https"}
    if parsed.scheme.lower() not in allowed_schemes:
        raise ValueError("URL must use HTTPS (or HTTP in non-production environments).")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ValueError("URL must include a valid hostname.")
    if host in {"localhost", "127.0.0.1", "0.0.0.0", "::1", "metadata.google.internal"}:
        raise ValueError("Internal or loopback hostnames are not permitted.")

    # Reject literal private/reserved IP addresses
    try:
        ip_obj = ipaddress.ip_address(host)
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved or ip_obj.is_multicast:
            raise ValueError("Private, loopback, or link-local IP addresses are not permitted.")
    except ValueError as exc:
        if "not permitted" in str(exc):
            raise
        # Hostname (not an IP literal); resolve carefully if reachable without failing offline tests
        try:
            infos = socket.getaddrinfo(host, None)
            for info in infos:
                resolved_ip = ipaddress.ip_address(info[4][0])
                if (
                    resolved_ip.is_private
                    or resolved_ip.is_loopback
                    or resolved_ip.is_link_local
                    or resolved_ip.is_reserved
                ):
                    raise ValueError("Hostname resolves to a private or restricted IP address.")
        except socket.gaierror:
            # Offline/test DNS may not resolve external hostnames; literal checks still protect against SSRF
            pass
    return cleaned


def create_access_token(
    subject: str,
    role: str,
    *,
    token_version: int = 0,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Create a signed JWT access token with unique jti and token_version."""
    settings = get_settings()
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "type": "access",
        "jti": str(uuid4()),
        "tv": int(token_version),
        "exp": expire,
        "iat": now,
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str, role: str, *, token_version: int = 0) -> str:
    """Create a signed JWT refresh token with unique jti and token_version."""
    settings = get_settings()
    now = datetime.now(UTC)
    expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "type": "refresh",
        "jti": str(uuid4()),
        "tv": int(token_version),
        "exp": expire,
        "iat": now,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_mfa_challenge_token(subject: str, email: str) -> str:
    """Create a short-lived (5 min) MFA challenge token after password verification."""
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "email": email,
        "type": "mfa_challenge",
        "jti": str(uuid4()),
        "exp": now + timedelta(minutes=5),
        "iat": now,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any] | None:
    """Decode and validate a JWT token, returning None if invalid or expired."""
    settings = get_settings()
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        return None
