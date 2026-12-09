"""Self-updating periodic synchronization engine for JAN NIDHI.

Runs automatically inside the FastAPI lifespan (no paid cron or separate Celery worker required)
so the platform keeps its open-data catalog, macro indicators, and configured API connectors up to date.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import logger
from app.database.connection import SessionLocal
from app.models import PlatformSetting, SyncHistory
from app.services.sync_service import sync_all_enabled_connectors

AUTO_SYNC_SETTING_KEY = "auto_sync_state"


def _as_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _get_or_init_setting(db: Session) -> PlatformSetting:
    settings = get_settings()
    row = db.scalar(select(PlatformSetting).where(PlatformSetting.key == AUTO_SYNC_SETTING_KEY))
    if not row:
        row = PlatformSetting(
            key=AUTO_SYNC_SETTING_KEY,
            value_json={
                "enabled": settings.AUTO_SYNC_ENABLED,
                "interval_minutes": settings.AUTO_SYNC_INTERVAL_MINUTES,
                "last_run_at": None,
                "next_run_at": None,
                "last_status": "never_run",
                "last_error": None,
                "records_fetched": 0,
                "records_inserted": 0,
                "records_updated": 0,
            },
            description="Automatic self-updating open-data synchronization status & schedule",
        )
        db.add(row)
        db.flush()
    return row


def get_auto_sync_status(db: Session) -> dict[str, Any]:
    """Return current auto-sync configuration and last/next scheduled execution timestamps."""
    settings = get_settings()
    row = db.scalar(select(PlatformSetting).where(PlatformSetting.key == AUTO_SYNC_SETTING_KEY))
    val = dict(row.value_json) if row and isinstance(row.value_json, dict) else {}

    last_run_iso = val.get("last_run_at")
    if not last_run_iso:
        latest_sync = db.scalar(
            select(SyncHistory.completed_at)
            .where(SyncHistory.completed_at.is_not(None))
            .order_by(SyncHistory.completed_at.desc())
            .limit(1)
        )
        if latest_sync:
            last_run_iso = _as_utc(latest_sync).isoformat()

    interval_minutes = int(val.get("interval_minutes") or settings.AUTO_SYNC_INTERVAL_MINUTES)
    enabled = bool(val.get("enabled", settings.AUTO_SYNC_ENABLED))

    next_run_iso = val.get("next_run_at")
    if not next_run_iso and last_run_iso and enabled:
        try:
            next_dt = _as_utc(datetime.fromisoformat(last_run_iso)) + timedelta(minutes=interval_minutes)
            next_run_iso = next_dt.isoformat()
        except ValueError:
            next_run_iso = None

    return {
        "enabled": enabled,
        "interval_minutes": interval_minutes,
        "last_run_at": last_run_iso,
        "next_run_at": next_run_iso,
        "last_status": val.get("last_status", "idle"),
        "last_error": val.get("last_error"),
        "records_fetched": int(val.get("records_fetched", 0)),
        "records_inserted": int(val.get("records_inserted", 0)),
        "records_updated": int(val.get("records_updated", 0)),
    }


def should_run_auto_sync(db: Session, *, interval_minutes: int | None = None) -> bool:
    """Return True when auto-sync has never run or is older than interval_minutes."""
    status = get_auto_sync_status(db)
    if not status["enabled"]:
        return False
    effective_interval = interval_minutes if interval_minutes is not None else status["interval_minutes"]
    last_run = status.get("last_run_at")
    if not last_run:
        return True
    try:
        last_dt = _as_utc(datetime.fromisoformat(str(last_run)))
    except ValueError:
        return True
    return (datetime.now(UTC) - last_dt) >= timedelta(minutes=max(1, effective_interval))


async def run_auto_sync_cycle() -> dict[str, Any]:
    """Execute one full automatic synchronization pass and persist updated schedule metadata."""
    settings = get_settings()
    now = datetime.now(UTC)
    with SessionLocal() as db:
        setting = _get_or_init_setting(db)
        cfg = dict(setting.value_json or {})
        enabled = bool(cfg.get("enabled", settings.AUTO_SYNC_ENABLED))
        interval_minutes = max(1, int(cfg.get("interval_minutes") or settings.AUTO_SYNC_INTERVAL_MINUTES))

        if not enabled:
            return {"status": "disabled"}

        try:
            summary = await sync_all_enabled_connectors(db)
            open_feed = summary.get("open_public_feed") or {}
            connectors = summary.get("connectors") or []
            fetched = int(open_feed.get("records_fetched", 0)) + sum(
                int(c.get("records_fetched", 0)) for c in connectors
            )
            inserted = int(open_feed.get("records_inserted", 0)) + sum(
                int(c.get("records_inserted", 0)) for c in connectors
            )
            updated = int(open_feed.get("records_updated", 0)) + sum(
                int(c.get("records_updated", 0)) for c in connectors
            )
            next_run = datetime.now(UTC) + timedelta(minutes=interval_minutes)
            setting.value_json = {
                "enabled": enabled,
                "interval_minutes": interval_minutes,
                "last_run_at": now.isoformat(),
                "next_run_at": next_run.isoformat(),
                "last_status": "success",
                "last_error": None,
                "records_fetched": fetched,
                "records_inserted": inserted,
                "records_updated": updated,
            }
            db.commit()
            logger.info(
                "Auto-sync completed: fetched=%s inserted=%s updated=%s next=%s",
                fetched,
                inserted,
                updated,
                next_run.isoformat(),
            )
            return setting.value_json
        except Exception as exc:  # noqa: BLE001
            logger.warning("Auto-sync cycle failed: %s", exc)
            next_retry = datetime.now(UTC) + timedelta(minutes=min(30, interval_minutes))
            setting.value_json = {
                **cfg,
                "enabled": enabled,
                "interval_minutes": interval_minutes,
                "last_run_at": now.isoformat(),
                "next_run_at": next_retry.isoformat(),
                "last_status": "failed",
                "last_error": str(exc)[:400],
            }
            db.commit()
            return setting.value_json


async def auto_sync_background_loop(stop_event: asyncio.Event) -> None:
    """Periodic background loop keeping JAN NIDHI synchronized automatically."""
    settings = get_settings()
    try:
        await asyncio.wait_for(stop_event.wait(), timeout=5.0)
        return
    except TimeoutError:
        pass

    if settings.AUTO_SYNC_ON_STARTUP:
        with SessionLocal() as db:
            due = should_run_auto_sync(db)
        if due:
            await run_auto_sync_cycle()

    while not stop_event.is_set():
        with SessionLocal() as db:
            status = get_auto_sync_status(db)
        interval_sec = max(60, int(status["interval_minutes"]) * 60)
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=interval_sec)
            break
        except TimeoutError:
            await run_auto_sync_cycle()
