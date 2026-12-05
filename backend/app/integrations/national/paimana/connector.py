from typing import Any

import httpx

from app.core.config import get_settings
from app.integrations.base_connector import BaseConnector


class PAIMANAConnector(BaseConnector):
    """Connector for MoSPI PAIMANA Central Sector Infrastructure Monitoring."""

    connector_key = "paimana"

    async def authenticate(self) -> bool:
        settings = get_settings()
        token = (self.connector.config_json.get("api_token") if self.connector else None) or settings.PAIMANA_API_TOKEN
        if not token:
            return False
        self._auth_headers = {"Authorization": f"Bearer {token}"}
        return True

    async def fetch_data(self, **params: Any) -> list[dict[str, Any]]:
        endpoint = params.get("endpoint") or (self.connector.config_json.get("endpoint") if self.connector else None)
        if not endpoint:
            return []
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(endpoint, headers=self._auth_headers)
            resp.raise_for_status()
            data = resp.json()
            return list(data.get("projects", [])) if isinstance(data, dict) else list(data)

    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(record, dict) or "project_code" not in record:
            return False, "Missing PAIMANA project_code"
        return True, None

    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_code": self.source.code,
            "external_record_id": str(record["project_code"]),
            "project_name": record.get("project_name"),
            "physical_progress_pct": record.get("physical_progress_pct"),
            "sanctioned_cost": record.get("original_cost"),
            "cumulative_expenditure": record.get("cumulative_expenditure"),
        }
