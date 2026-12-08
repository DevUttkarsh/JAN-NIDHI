import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.models import ApiConnector, GovernmentSource, RawApiRecord, SyncHistory


@dataclass
class SyncResult:
    status: str  # success | partial | failed | skipped
    records_fetched: int = 0
    records_inserted: int = 0
    records_updated: int = 0
    records_failed: int = 0
    error_message: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseConnector(ABC):
    """Abstract base class for all Central, State, and Local government connectors."""

    connector_key: str = "base"

    def __init__(self, db: Session, source: GovernmentSource, connector: ApiConnector | None = None):
        self.db = db
        self.source = source
        self.connector = connector
        self._auth_headers: dict[str, str] = {}

    @abstractmethod
    async def authenticate(self) -> bool:
        """Authenticate against the authorized government API. Returns False if credentials are missing."""

    @abstractmethod
    async def fetch_data(self, **params: Any) -> list[dict[str, Any]]:
        """Fetch raw records from the government API endpoint."""

    @abstractmethod
    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        """Validate schema and required traceability fields on a raw record."""

    @abstractmethod
    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        """Transform source-specific fields into canonical JAN NIDHI format."""

    def save_raw_record(
        self,
        external_record_id: str,
        payload: dict[str, Any],
        endpoint_url: str | None = None,
    ) -> RawApiRecord:
        """Persist immutable raw API payload for auditability and reproducibility."""
        payload_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
        ).hexdigest()

        existing = self.db.scalar(
            select(RawApiRecord).where(
                RawApiRecord.source_id == self.source.id,
                RawApiRecord.external_record_id == external_record_id,
                RawApiRecord.payload_hash == payload_hash,
            )
        )
        if existing:
            return existing

        raw = RawApiRecord(
            source_id=self.source.id,
            external_record_id=external_record_id,
            endpoint_url=endpoint_url or self.source.base_url,
            payload_hash=payload_hash,
            raw_payload=payload,
            fetched_at=datetime.now(UTC),
        )
        self.db.add(raw)
        self.db.flush()
        return raw

    def persist_normalized_record(self, normalized: dict[str, Any], raw_record: RawApiRecord) -> str:
        """Persist normalized records into canonical JAN NIDHI domain tables."""
        from app.services.open_data_ingestion import persist_normalized_project_record

        return persist_normalized_project_record(
            self.db,
            source=self.source,
            normalized=normalized,
            raw_record=raw_record,
        )

    async def synchronize(self, **params: Any) -> SyncResult:
        """Execute full synchronization workflow with SyncHistory tracking."""
        started_at = datetime.now(UTC)
        history = SyncHistory(
            source_id=self.source.id,
            connector_id=self.connector.id if self.connector else None,
            status="started",
            started_at=started_at,
        )
        self.db.add(history)
        self.db.flush()

        try:
            authed = await self.authenticate()
            if not authed:
                result = SyncResult(
                    status="skipped",
                    error_message="Authorization credentials or dataset configuration not provided for this source.",
                )
                self._finalize_history(history, result)
                return result

            raw_items = await self.fetch_data(**params)
            inserted = 0
            updated = 0
            failed = 0

            for item in raw_items:
                valid, err = self.validate_response(item)
                if not valid:
                    failed += 1
                    logger.warning("Validation failed for %s: %s", self.source.code, err)
                    continue
                ext_id = str(item.get("id") or item.get("external_record_id") or hash(json.dumps(item, sort_keys=True, default=str)))
                raw_rec = self.save_raw_record(ext_id, item)
                normalized = self.normalize_data(item)
                outcome = self.persist_normalized_record(normalized, raw_rec)
                if outcome == "inserted":
                    inserted += 1
                elif outcome == "updated":
                    updated += 1

            status = "success" if failed == 0 else ("partial" if inserted + updated > 0 else "failed")
            result = SyncResult(
                status=status,
                records_fetched=len(raw_items),
                records_inserted=inserted,
                records_updated=updated,
                records_failed=failed,
            )
            self.source.last_synced_at = datetime.now(UTC)
            self.source.last_error = None
            self._finalize_history(history, result)
            return result
        except Exception as exc:  # noqa: BLE001
            logger.exception("Sync failed for connector %s", self.connector_key)
            result = SyncResult(status="failed", error_message=str(exc))
            self.source.last_error = str(exc)
            self._finalize_history(history, result)
            return result

    def _finalize_history(self, history: SyncHistory, result: SyncResult) -> None:
        now = datetime.now(UTC)
        history.status = result.status
        history.records_fetched = result.records_fetched
        history.records_inserted = result.records_inserted
        history.records_updated = result.records_updated
        history.records_failed = result.records_failed
        history.error_message = result.error_message
        history.completed_at = now
        if self.connector:
            self.connector.last_run_status = result.status
            self.connector.last_run_at = now
        self.db.commit()

    def get_sync_status(self) -> dict[str, Any]:
        """Return latest synchronization metadata for this connector."""
        latest = self.db.scalar(
            select(SyncHistory)
            .where(SyncHistory.source_id == self.source.id)
            .order_by(SyncHistory.started_at.desc())
            .limit(1)
        )
        return {
            "source_code": self.source.code,
            "connector_key": self.connector_key,
            "integration_status": self.source.integration_status,
            "last_synced_at": self.source.last_synced_at.isoformat() if self.source.last_synced_at else None,
            "latest_run_status": latest.status if latest else "never_run",
            "latest_error": latest.error_message if latest else self.source.last_error,
        }
