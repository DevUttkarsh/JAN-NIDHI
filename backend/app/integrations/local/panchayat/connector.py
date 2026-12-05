from typing import Any

import httpx

from app.core.config import get_settings
from app.integrations.base_connector import BaseConnector


class EGramSwarajConnector(BaseConnector):
    """Connector for eGramSwaraj Panchayati Raj GPDP and grant datasets."""

    connector_key = "egramswaraj"

    async def authenticate(self) -> bool:
        settings = get_settings()
        token = (self.connector.config_json.get("api_token") if self.connector else None) or settings.EGRAMSWARAJ_API_TOKEN
        endpoint = self.connector.config_json.get("endpoint") if self.connector else None
        if not token or not endpoint:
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
            return list(data.get("works", [])) if isinstance(data, dict) else list(data)

    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(record, dict) or not (record.get("work_code") or record.get("id")):
            return False, "Missing eGramSwaraj work_code"
        return True, None

    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_code": self.source.code,
            "external_record_id": str(record.get("work_code") or record.get("id")),
            "panchayat_name": record.get("panchayat_name"),
            "work_name": record.get("work_name"),
            "estimated_cost": record.get("estimated_cost"),
            "expenditure": record.get("expenditure"),
        }
