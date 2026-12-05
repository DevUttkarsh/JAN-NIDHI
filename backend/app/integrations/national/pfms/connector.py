from typing import Any

import httpx

from app.core.config import get_settings
from app.integrations.base_connector import BaseConnector


class PFMSConnector(BaseConnector):
    """Connector for Public Financial Management System (PFMS) authorized feeds."""

    connector_key = "pfms"

    async def authenticate(self) -> bool:
        settings = get_settings()
        token = (self.connector.config_json.get("api_token") if self.connector else None) or settings.PFMS_API_TOKEN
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
            payload = resp.json()
            return list(payload.get("data", [])) if isinstance(payload, dict) else list(payload)

    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(record, dict) or ("sanction_id" not in record and "release_id" not in record and "id" not in record):
            return False, "Missing PFMS record identifier"
        return True, None

    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_code": self.source.code,
            "external_record_id": str(record.get("release_id") or record.get("sanction_id") or record.get("id")),
            "scheme_code": record.get("scheme_code"),
            "release_amount": record.get("release_amount"),
            "expenditure_amount": record.get("expenditure_amount"),
            "financial_year": record.get("financial_year"),
        }
