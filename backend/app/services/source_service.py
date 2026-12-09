from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ApiConnector, GovernmentLevel, GovernmentSource, State
from app.services.auto_sync import get_auto_sync_status


def list_sources_and_coverage(db: Session) -> dict:
    rows = db.execute(
        select(GovernmentSource, GovernmentLevel.name, State.name)
        .join(GovernmentLevel, GovernmentSource.government_level_id == GovernmentLevel.id, isouter=True)
        .join(State, GovernmentSource.state_id == State.id, isouter=True)
        .order_by(GovernmentSource.source_type, GovernmentSource.name)
    ).all()

    sources = []
    for src, lvl_name, st_name in rows:
        connectors = list(db.scalars(select(ApiConnector).where(ApiConnector.source_id == src.id)).all())
        sources.append(
            {
                "id": str(src.id),
                "code": src.code,
                "name": src.name,
                "source_type": src.source_type,
                "government_level": lvl_name,
                "state_name": st_name,
                "base_url": src.base_url,
                "dataset_categories": src.dataset_categories,
                "integration_status": src.integration_status,
                "update_frequency": src.update_frequency,
                "coverage_limitations": src.coverage_limitations,
                "last_error": src.last_error,
                "last_synced_at": src.last_synced_at.isoformat() if src.last_synced_at else None,
                "connectors": [
                    {
                        "id": str(c.id),
                        "connector_key": c.connector_key,
                        "display_name": c.display_name,
                        "is_enabled": c.is_enabled,
                        "schedule_cron": c.schedule_cron,
                        "last_run_status": c.last_run_status,
                        "last_run_at": c.last_run_at.isoformat() if c.last_run_at else None,
                    }
                    for c in connectors
                ],
            }
        )

    states = list(db.scalars(select(State).order_by(State.entity_type, State.name)).all())
    coverage_matrix = [
        {
            "state_id": str(s.id),
            "name": s.name,
            "slug": s.slug,
            "code": s.code,
            "entity_type": s.entity_type,
            "integration_status": s.integration_status,
        }
        for s in states
    ]

    return {
        "sources": sources,
        "coverage_matrix": coverage_matrix,
        "auto_sync": get_auto_sync_status(db),
    }
