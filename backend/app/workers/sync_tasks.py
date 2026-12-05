import asyncio
from uuid import UUID

from sqlalchemy import select

from app.core.logging import logger
from app.database.connection import SessionLocal
from app.models import ApiConnector
from app.services.sync_service import trigger_connector_sync
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.sync_tasks.sync_connector_task")
def sync_connector_task(connector_id: str) -> dict:
    """Run synchronization for a single enabled government API connector."""
    with SessionLocal() as db:
        return asyncio.run(trigger_connector_sync(db, UUID(connector_id)))


@celery_app.task(name="app.workers.sync_tasks.sync_all_enabled_connectors")
def sync_all_enabled_connectors() -> list[dict]:
    """Synchronize all enabled connectors sequentially with isolated error handling."""
    results: list[dict] = []
    with SessionLocal() as db:
        connectors = list(db.scalars(select(ApiConnector).where(ApiConnector.is_enabled.is_(True))).all())
        for conn in connectors:
            try:
                res = asyncio.run(trigger_connector_sync(db, conn.id))
                results.append(res)
            except Exception as exc:  # noqa: BLE001
                logger.error("Scheduled sync failed for connector %s: %s", conn.connector_key, exc)
                results.append({"connector_id": str(conn.id), "status": "failed", "error_message": str(exc)})
    return results
