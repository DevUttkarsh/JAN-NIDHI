"""Persistent rate limiter for JAN NIDHI AI Assistant.

Rules:
- Unauthenticated guests: max 3 messages total per client IP (persists across page refreshes).
- Authenticated users: max 7 messages per 60-second sliding window (1st msg starts 60s timer;
  8th msg allowed 60s after 1st, 9th msg allowed 60s after 2nd, etc.).
"""

from __future__ import annotations

import math
import time
from threading import Lock

from fastapi import HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PlatformSetting

GUEST_MAX_MESSAGES_PER_IP = 3
USER_MAX_MESSAGES_PER_WINDOW = 7
USER_WINDOW_SECONDS = 60.0

_RATE_KEY_PREFIX = "chatbot_rl_"
_LOCK = Lock()


def get_client_ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for") or request.headers.get("X-Forwarded-For")
    if xff:
        first = xff.split(",")[0].strip()
        if first:
            return first
    real_ip = request.headers.get("x-real-ip") or request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    return request.client.host if request.client else "unknown"


def _load_bucket(db: Session, key: str) -> dict:
    row = db.scalar(select(PlatformSetting).where(PlatformSetting.key == key))
    if row and isinstance(row.value_json, dict):
        return dict(row.value_json)
    return {}


def _save_bucket(db: Session, key: str, payload: dict, desc: str) -> None:
    row = db.scalar(select(PlatformSetting).where(PlatformSetting.key == key))
    if row:
        row.value_json = payload
    else:
        row = PlatformSetting(key=key, value_json=payload, description=desc)
        db.add(row)
    db.commit()


def enforce_chatbot_rate_limit(
    db: Session,
    *,
    request: Request,
    user_id: str | None,
    now_ts: float | None = None,
) -> None:
    """Enforce guest IP limit (3 total) or authenticated sliding window (7 per 60s)."""
    now = now_ts if now_ts is not None else time.time()

    with _LOCK:
        if user_id:
            key = f"{_RATE_KEY_PREFIX}user_{user_id}"
            bucket = _load_bucket(db, key)
            raw_ts = bucket.get("timestamps") or []
            active_ts = sorted(float(t) for t in raw_ts if 0 <= (now - float(t)) < USER_WINDOW_SECONDS)

            if len(active_ts) >= USER_MAX_MESSAGES_PER_WINDOW:
                oldest = active_ts[0]
                wait_seconds = max(1, int(math.ceil(USER_WINDOW_SECONDS - (now - oldest))))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=(
                        f"Rate limit reached (7 messages per minute). "
                        f"Please wait {wait_seconds}s before sending your next message."
                    ),
                    headers={"Retry-After": str(wait_seconds)},
                )

            active_ts.append(now)
            _save_bucket(
                db,
                key,
                {"timestamps": active_ts},
                "Authenticated chatbot sliding-window rate limit",
            )
            return

        client_ip = get_client_ip(request)
        key = f"{_RATE_KEY_PREFIX}ip_{client_ip}"
        bucket = _load_bucket(db, key)
        count = int(bucket.get("count") or 0)
        if count >= GUEST_MAX_MESSAGES_PER_IP:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=(
                    "Guest limit reached (3 messages max per IP). "
                    "Please Sign In to continue using JAN NIDHI AI."
                ),
            )

        _save_bucket(
            db,
            key,
            {"count": count + 1, "last_seen_at": now},
            "Guest IP chatbot limit (max 3)",
        )
