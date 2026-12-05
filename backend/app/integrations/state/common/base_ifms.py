from typing import Any

import httpx

from app.integrations.base_connector import BaseConnector


class BaseStateIFMSConnector(BaseConnector):
    """Shared connector base for State Integrated Financial Management Systems (IFMS)."""

    state_code: str = "IN"
    connector_key = "state_ifms_common"

    async def authenticate(self) -> bool:
        if not self.connector:
            return False
        token = self.connector.config_json.get("api_token")
        endpoint = self.connector.config_json.get("endpoint")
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
            return list(data.get("records", [])) if isinstance(data, dict) else list(data)

    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(record, dict) or not record.get("id"):
            return False, f"Invalid {self.state_code} IFMS record: missing id"
        return True, None

    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_code": self.source.code,
            "state_code": self.state_code,
            "external_record_id": str(record["id"]),
            "department": record.get("department"),
            "scheme": record.get("scheme"),
            "sanctioned": record.get("sanctioned"),
            "released": record.get("released"),
            "expenditure": record.get("expenditure"),
        }
