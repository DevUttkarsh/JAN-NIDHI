from typing import Any

import httpx

from app.core.config import get_settings
from app.integrations.base_connector import BaseConnector, SyncResult
from app.services.open_data_ingestion import sync_live_open_public_feeds


class DataGovInConnector(BaseConnector):
    """Connector for Open Government Data (OGD) Platform India — api.data.gov.in."""

    connector_key = "data_gov_in"

    async def authenticate(self) -> bool:
        settings = get_settings()
        api_key = (self.connector.config_json.get("api_key") if self.connector else None) or settings.DATA_GOV_API_KEY
        if not api_key:
            return False
        self._auth_headers = {"api-key": api_key}
        return True

    async def synchronize(self, **params: Any) -> SyncResult:
        """Use api.data.gov.in when DATA_GOV_API_KEY is set, else sync live keyless OGD catalog & macro feeds."""
        settings = get_settings()
        if await self.authenticate():
            return await super().synchronize(**params)
        if settings.ENVIRONMENT == "test":
            return await super().synchronize(**params)
        live = await sync_live_open_public_feeds(self.db)
        return SyncResult(
            status=live.get("status", "skipped"),
            records_fetched=int(live.get("records_fetched", 0)),
            records_inserted=int(live.get("records_inserted", 0)),
            records_updated=int(live.get("records_updated", 0)),
            error_message=None
            if live.get("status") == "success"
            else "DATA_GOV_API_KEY not configured and public catalog fetch returned no records.",
            metadata=live,
        )

    async def fetch_data(self, **params: Any) -> list[dict[str, Any]]:
        cfg = self.connector.config_json if self.connector else {}
        resource_ids: list[str] = []
        if params.get("resource_id"):
            resource_ids = [str(params["resource_id"])]
        elif cfg.get("resource_id"):
            resource_ids = [str(cfg["resource_id"])]
        elif cfg.get("discovered_resource_ids"):
            resource_ids = [str(r) for r in cfg["discovered_resource_ids"][:5]]

        if not resource_ids:
            return []

        all_records: list[dict[str, Any]] = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            for rid in resource_ids:
                url = f"{self.source.base_url.rstrip('/')}/resource/{rid}"
                query = {
                    "api-key": self._auth_headers.get("api-key", ""),
                    "format": "json",
                    "limit": params.get("limit", 50),
                    "offset": params.get("offset", 0),
                }
                response = await client.get(url, params=query)
                response.raise_for_status()
                data = response.json()
                for rec in data.get("records", []):
                    if isinstance(rec, dict):
                        rec.setdefault("_resource_id", rid)
                        all_records.append(rec)
        return all_records

    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(record, dict) or not record:
            return False, "Empty or non-object OGD record"
        return True, None

    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_code": self.source.code,
            "external_record_id": str(
                record.get("id")
                or record.get("scheme_code")
                or record.get("work_code")
                or record.get("_id")
                or f"{record.get('_resource_id', 'ogd')}-{abs(hash(str(record))) % 1000000}"
            ),
            "state_name": record.get("state") or record.get("state_name") or record.get("state_ut"),
            "district_name": record.get("district") or record.get("district_name"),
            "scheme_name": record.get("scheme") or record.get("scheme_name"),
            "project_name": record.get("project_name") or record.get("work_name") or record.get("city_name"),
            "allocated_amount": record.get("allocated") or record.get("budget_estimate") or record.get("funds_allocated"),
            "sanctioned": record.get("sanctioned") or record.get("approved_cost"),
            "released_amount": record.get("released") or record.get("central_release") or record.get("funds_released"),
            "expenditure_amount": record.get("expenditure") or record.get("utilization") or record.get("funds_utilized"),
            "financial_year": record.get("financial_year") or record.get("year"),
        }
