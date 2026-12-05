from typing import Any

import httpx

from app.integrations.base_connector import BaseConnector


class DistrictPortalConnector(BaseConnector):
    """Connector for District Collectorate public works disclosures."""

    connector_key = "district_portal"

    async def authenticate(self) -> bool:
        if not self.connector:
            return False
        return bool(self.connector.config_json.get("endpoint"))

    async def fetch_data(self, **params: Any) -> list[dict[str, Any]]:
        endpoint = params.get("endpoint") or (self.connector.config_json.get("endpoint") if self.connector else None)
        if not endpoint:
            return []
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(endpoint)
            resp.raise_for_status()
            data = resp.json()
            return list(data.get("records", [])) if isinstance(data, dict) else list(data)

    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(record, dict) or not record.get("id"):
            return False, "Missing district record id"
        return True, None

    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_code": self.source.code,
            "external_record_id": str(record["id"]),
            "district_name": record.get("district_name"),
            "project_name": record.get("project_name"),
        }
