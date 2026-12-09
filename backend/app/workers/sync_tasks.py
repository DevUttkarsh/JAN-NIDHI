import asyncio
from uuid import UUID

from app.database.connection import SessionLocal
from app.services.sync_service import sync_all_enabled_connectors as run_full_sync
from app.services.sync_service import trigger_connector_sync
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.sync_tasks.sync_connector_task")
def sync_connector_task(connector_id: str) -> dict:
    """Run synchronization for a single enabled government API connector."""
    with SessionLocal() as db:
        return asyncio.run(trigger_connector_sync(db, UUID(connector_id)))


@celery_app.task(name="app.workers.sync_tasks.sync_all_enabled_connectors")
def sync_all_enabled_connectors() -> dict:
    """Synchronize live open feeds plus all enabled connectors cleanly."""
    with SessionLocal() as db:
        return asyncio.run(run_full_sync(db))
