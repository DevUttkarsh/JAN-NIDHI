from typing import Any

import httpx

from app.core.config import get_settings
from app.integrations.base_connector import BaseConnector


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

    async def fetch_data(self, **params: Any) -> list[dict[str, Any]]:
        resource_id = params.get("resource_id") or (
            self.connector.config_json.get("resource_id") if self.connector else None
        )
        if not resource_id:
            return []

        url = f"{self.source.base_url.rstrip('/')}/resource/{resource_id}"
        query = {
            "api-key": self._auth_headers.get("api-key", ""),
            "format": "json",
            "limit": params.get("limit", 50),
            "offset": params.get("offset", 0),
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, params=query)
            response.raise_for_status()
            data = response.json()
            return list(data.get("records", []))

    def validate_response(self, record: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(record, dict) or not record:
            return False, "Empty or non-object OGD record"
        return True, None

    def normalize_data(self, record: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_code": self.source.code,
            "external_record_id": str(record.get("id") or record.get("scheme_code") or record.get("_id") or "unknown"),
            "state_name": record.get("state") or record.get("state_name"),
            "district_name": record.get("district") or record.get("district_name"),
            "scheme_name": record.get("scheme") or record.get("scheme_name"),
            "allocated_amount": record.get("allocated") or record.get("budget_estimate"),
            "released_amount": record.get("released") or record.get("central_release"),
            "expenditure_amount": record.get("expenditure") or record.get("utilization"),
            "financial_year": record.get("financial_year") or record.get("year"),
        }
