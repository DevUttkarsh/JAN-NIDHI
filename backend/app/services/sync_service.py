from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.integrations.connector_registry import get_connector_instance
from app.models import ApiConnector, GovernmentSource, SyncHistory


async def trigger_connector_sync(db: Session, connector_id: UUID) -> dict:
    connector = db.get(ApiConnector, connector_id)
    if not connector:
        raise ValueError("Connector not found")
    source = db.get(GovernmentSource, connector.source_id)
    if not source:
        raise ValueError("Associated GovernmentSource not found")

    instance = get_connector_instance(db, source=source, connector=connector)
    result = await instance.synchronize()
    return {
        "connector_id": str(connector.id),
        "source_code": source.code,
        "status": result.status,
        "records_fetched": result.records_fetched,
        "records_inserted": result.records_inserted,
        "records_updated": result.records_updated,
        "records_failed": result.records_failed,
        "error_message": result.error_message,
    }


def list_sync_history(db: Session, limit: int = 50) -> list[dict]:
    rows = db.execute(
        select(SyncHistory, GovernmentSource.name, GovernmentSource.code)
        .join(GovernmentSource, SyncHistory.source_id == GovernmentSource.id)
        .order_by(SyncHistory.started_at.desc())
        .limit(limit)
    ).all()
    return [
        {
            "id": str(sh.id),
            "source_id": str(sh.source_id),
            "source_name": sname,
            "source_code": scode,
            "status": sh.status,
            "records_fetched": sh.records_fetched,
            "records_inserted": sh.records_inserted,
            "records_updated": sh.records_updated,
            "records_failed": sh.records_failed,
            "error_message": sh.error_message,
            "started_at": sh.started_at.isoformat(),
            "completed_at": sh.completed_at.isoformat() if sh.completed_at else None,
        }
        for sh, sname, scode in rows
    ]
