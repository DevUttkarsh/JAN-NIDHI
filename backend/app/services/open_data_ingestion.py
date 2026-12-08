"""Live public open-data fetching and canonical JAN NIDHI persistence helpers."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.database.connection import SessionLocal
from app.models import (
    ApiConnector,
    Department,
    District,
    Document,
    Expenditure,
    FinancialYear,
    FundAllocation,
    FundRelease,
    FundSanction,
    GeographicalLocation,
    GovernmentLevel,
    GovernmentSource,
    Project,
    ProjectProgress,
    RawApiRecord,
    Scheme,
    State,
    SyncHistory,
)
from app.services.document_service import register_approved_document
from app.services.normalization_service import (
    normalize_currency_amount,
    normalize_financial_year_label,
)

OGD_CATALOG_URL = "https://www.data.gov.in/backend/dmspublic/v1/resources"
WORLDBANK_INDIA_URL = "https://api.worldbank.org/v2/country/IND/indicator/{indicator}"

DEFAULT_OGD_QUERIES = [
    "expenditure",
    "PMGSY",
    "Jal Jeevan",
    "AMRUT",
    "Smart City",
    "MGNREGA",
    "budget",
]

WORLDBANK_INDICATORS = [
    ("GC.XPN.TOTL.CN", "Central Government Total Expense (Current LCU / INR)"),
    ("GC.REV.XGRT.CN", "Central Government Revenue Excluding Grants (Current LCU / INR)"),
    ("NE.CON.GOVT.CN", "General Government Final Consumption Expenditure (Current LCU / INR)"),
]


def _slugify(text: str) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "-" for ch in text.strip())
    while "--" in cleaned:
        cleaned = cleaned.replace("--", "-")
    return cleaned.strip("-")[:110] or "record"


def _payload_hash(payload: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


async def fetch_live_ogd_catalog(
    queries: list[str] | None = None,
    limit_per_query: int = 5,
) -> list[dict[str, Any]]:
    """Fetch real dataset metadata and resource UUIDs from data.gov.in public catalog."""
    search_terms = queries or DEFAULT_OGD_QUERIES
    seen_uuids: set[str] = set()
    results: list[dict[str, Any]] = []

    async with httpx.AsyncClient(timeout=20.0) as client:
        for term in search_terms:
            try:
                resp = await client.get(
                    OGD_CATALOG_URL,
                    params={"format": "json", "limit": limit_per_query, "query": term},
                    headers={"Accept": "application/json"},
                )
                if resp.status_code != 200:
                    continue
                payload = resp.json()
                rows = (payload.get("data") or {}).get("rows") or []
                for row in rows:
                    uuid_val = "".join(str(x) for x in (row.get("uuid") or [])).strip()
                    if not uuid_val or uuid_val in seen_uuids:
                        continue
                    seen_uuids.add(uuid_val)
                    title = "".join(str(x) for x in (row.get("title") or [])).strip()
                    catalog_title = "".join(str(x) for x in (row.get("catalog_title") or [])).strip()
                    ministries = [str(x).strip() for x in (row.get("ministry_department") or []) if str(x).strip()]
                    state_dept = [str(x).strip() for x in (row.get("state_department") or []) if str(x).strip()]
                    govt_type = "".join(str(x) for x in (row.get("govt_type") or [])).strip()
                    is_api = "".join(str(x) for x in (row.get("is_api_available") or [])).strip() == "1"
                    node_alias = "".join(str(x) for x in (row.get("node_alias") or [])).strip()
                    datafile = "".join(str(x) for x in (row.get("datafile") or [])).strip()
                    results.append(
                        {
                            "id": uuid_val,
                            "resource_id": uuid_val,
                            "query_term": term,
                            "title": title or catalog_title or uuid_val,
                            "catalog_title": catalog_title,
                            "ministry_department": ministries,
                            "state_department": state_dept,
                            "govt_type": govt_type or "Central",
                            "is_api_available": is_api,
                            "portal_url": f"https://www.data.gov.in{node_alias}" if node_alias else "https://www.data.gov.in",
                            "api_endpoint": f"https://api.data.gov.in/resource/{uuid_val}" if is_api else None,
                            "datafile_url": datafile or None,
                        }
                    )
            except Exception as exc:  # noqa: BLE001
                logger.warning("OGD catalog query '%s' failed: %s", term, exc)

    return results


async def fetch_live_worldbank_india_fiscal() -> list[dict[str, Any]]:
    """Fetch official World Bank macro fiscal series for India (keyless open API)."""
    rows: list[dict[str, Any]] = []
    async with httpx.AsyncClient(timeout=20.0) as client:
        for code, label in WORLDBANK_INDICATORS:
            try:
                resp = await client.get(
                    WORLDBANK_INDIA_URL.format(indicator=code),
                    params={"format": "json", "per_page": 5},
                )
                if resp.status_code != 200:
                    continue
                data = resp.json()
                if not isinstance(data, list) or len(data) < 2 or not isinstance(data[1], list):
                    continue
                observations = [
                    {"year": item.get("date"), "value_inr": item.get("value")}
                    for item in data[1]
                    if item.get("value") is not None
                ]
                if observations:
                    rows.append(
                        {
                            "id": f"WB-IND-{code}",
                            "indicator_code": code,
                            "title": f"India Macro Fiscal Indicator — {label}",
                            "source_url": f"https://data.worldbank.org/indicator/{code}?locations=IN",
                            "observations": observations,
                        }
                    )
            except Exception as exc:  # noqa: BLE001
                logger.warning("World Bank indicator '%s' fetch failed: %s", code, exc)
    return rows


def persist_normalized_project_record(
    db: Session,
    *,
    source: GovernmentSource,
    normalized: dict[str, Any],
    raw_record: RawApiRecord,
) -> str:
    """Upsert normalized project/financial records into JAN NIDHI domain tables."""
    ext_id = str(normalized.get("external_record_id") or "").strip()
    if not ext_id or ext_id == "unknown":
        return "skipped"

    state_obj: State | None = None
    if normalized.get("state_code"):
        state_obj = db.scalar(select(State).where(State.code == str(normalized["state_code"]).upper()))
    if not state_obj and normalized.get("state_name"):
        st_name = str(normalized["state_name"]).strip().lower()
        state_obj = next(
            (s for s in db.scalars(select(State)).all() if s.name.lower() == st_name),
            None,
        )
    if not state_obj:
        state_obj = db.scalar(select(State).where(State.integration_status != "not_integrated").limit(1))
    if not state_obj:
        return "skipped"

    district_obj: District | None = None
    if normalized.get("district_name"):
        d_name = str(normalized["district_name"]).strip()
        district_obj = db.scalar(
            select(District).where(District.state_id == state_obj.id, District.name == d_name)
        )
        if not district_obj:
            district_obj = District(
                state_id=state_obj.id,
                name=d_name,
                slug=_slugify(f"{state_obj.code}-{d_name}"),
                latitude=state_obj.latitude,
                longitude=state_obj.longitude,
                integration_status="active",
            )
            db.add(district_obj)
            db.flush()
    if not district_obj:
        district_obj = db.scalar(select(District).where(District.state_id == state_obj.id).limit(1))

    scheme_name = str(normalized.get("scheme_name") or normalized.get("scheme") or "").strip()
    scheme_obj: Scheme | None = None
    if normalized.get("scheme_code"):
        scheme_obj = db.scalar(select(Scheme).where(Scheme.scheme_code == str(normalized["scheme_code"]).strip()))
    if not scheme_obj and scheme_name:
        scheme_obj = next(
            (s for s in db.scalars(select(Scheme)).all() if s.name.lower() == scheme_name.lower()),
            None,
        )
    if not scheme_obj:
        scheme_obj = db.scalar(select(Scheme).limit(1))

    dept_obj = db.get(Department, scheme_obj.department_id) if scheme_obj else db.scalar(select(Department).limit(1))
    if not dept_obj or not scheme_obj:
        return "skipped"

    central_lvl = db.scalar(select(GovernmentLevel).where(GovernmentLevel.code == "central"))
    lvl_id = source.government_level_id or (central_lvl.id if central_lvl else dept_obj.government_level_id)

    proj_code = f"API-{source.code[:6]}-{ext_id[:36]}"
    title = str(
        normalized.get("project_name")
        or normalized.get("work_name")
        or scheme_name
        or f"{source.code} Record {ext_id}"
    ).strip()[:255]

    now = datetime.now(UTC)
    existing = db.scalar(select(Project).where(Project.project_code == proj_code))
    outcome = "updated" if existing else "inserted"

    phys_raw = normalized.get("physical_progress_pct")
    phys_pct = float(phys_raw) if phys_raw is not None and str(phys_raw).strip() != "" else None

    if not existing:
        loc = GeographicalLocation(
            state_id=state_obj.id,
            district_id=district_obj.id if district_obj else None,
            address_text=f"{district_obj.name}, {state_obj.name}" if district_obj else state_obj.name,
            latitude=district_obj.latitude if district_obj else state_obj.latitude,
            longitude=district_obj.longitude if district_obj else state_obj.longitude,
            coordinate_source=f"{source.code} API sync",
        )
        db.add(loc)
        db.flush()

        existing = Project(
            project_code=proj_code,
            name=title,
            description=f"Synchronized from {source.name} (external record {ext_id}).",
            government_level_id=lvl_id,
            department_id=dept_obj.id,
            scheme_id=scheme_obj.id,
            state_id=state_obj.id,
            district_id=district_obj.id if district_obj else None,
            location_id=loc.id,
            status="completed" if phys_pct == 100.0 else "in_progress",
            official_physical_progress_pct=phys_pct,
            physical_progress_reported_at=now.date() if phys_pct is not None else None,
            source_id=source.id,
            external_record_id=ext_id,
            raw_record_id=raw_record.id,
            source_url=source.base_url,
            fetched_at=now,
            last_synced_at=now,
            verification_status="unverified",
        )
        db.add(existing)
        db.flush()
    else:
        existing.name = title
        if phys_pct is not None:
            existing.official_physical_progress_pct = phys_pct
            existing.physical_progress_reported_at = now.date()
        existing.last_synced_at = now
        existing.raw_record_id = raw_record.id

    fy_label = normalize_financial_year_label(normalized.get("financial_year")) or "2025-26"
    fy_obj = db.scalar(select(FinancialYear).where(FinancialYear.label == fy_label))
    if not fy_obj:
        fy_obj = db.scalar(select(FinancialYear).where(FinancialYear.is_current.is_(True)))
    if not fy_obj:
        return outcome

    allocated = normalize_currency_amount(normalized.get("allocated_amount"))
    sanctioned = normalize_currency_amount(normalized.get("sanctioned") or normalized.get("sanctioned_cost"))
    released = normalize_currency_amount(normalized.get("released_amount") or normalized.get("release_amount") or normalized.get("released"))
    expenditure = normalize_currency_amount(
        normalized.get("expenditure_amount") or normalized.get("cumulative_expenditure") or normalized.get("expenditure")
    )

    if allocated is not None and not db.scalar(
        select(FundAllocation).where(FundAllocation.project_id == existing.id, FundAllocation.financial_year_id == fy_obj.id)
    ):
        db.add(
            FundAllocation(
                project_id=existing.id,
                scheme_id=scheme_obj.id,
                department_id=dept_obj.id,
                state_id=state_obj.id,
                district_id=district_obj.id if district_obj else None,
                financial_year_id=fy_obj.id,
                amount=allocated,
                allocation_date=now.date(),
                remarks="Synchronized via connector API",
                source_id=source.id,
                external_record_id=f"ALLOC-{ext_id}",
                raw_record_id=raw_record.id,
                source_url=source.base_url,
                fetched_at=now,
                last_synced_at=now,
            )
        )

    if sanctioned is not None and not db.scalar(
        select(FundSanction).where(FundSanction.project_id == existing.id, FundSanction.financial_year_id == fy_obj.id)
    ):
        db.add(
            FundSanction(
                project_id=existing.id,
                scheme_id=scheme_obj.id,
                department_id=dept_obj.id,
                state_id=state_obj.id,
                district_id=district_obj.id if district_obj else None,
                financial_year_id=fy_obj.id,
                amount=sanctioned,
                sanction_order_no=f"SYNC-{ext_id[:40]}",
                sanction_date=now.date(),
                source_id=source.id,
                external_record_id=f"SANC-{ext_id}",
                raw_record_id=raw_record.id,
                source_url=source.base_url,
                fetched_at=now,
                last_synced_at=now,
            )
        )

    if released is not None and not db.scalar(
        select(FundRelease).where(FundRelease.project_id == existing.id, FundRelease.external_record_id == f"REL-{ext_id}-{fy_label}")
    ):
        db.add(
            FundRelease(
                project_id=existing.id,
                scheme_id=scheme_obj.id,
                department_id=dept_obj.id,
                state_id=state_obj.id,
                district_id=district_obj.id if district_obj else None,
                financial_year_id=fy_obj.id,
                amount=released,
                release_date=now.date(),
                release_order_no=f"REL-{ext_id[:36]}",
                source_id=source.id,
                external_record_id=f"REL-{ext_id}-{fy_label}",
                raw_record_id=raw_record.id,
                source_url=source.base_url,
                fetched_at=now,
                last_synced_at=now,
            )
        )

    if expenditure is not None and not db.scalar(
        select(Expenditure).where(Expenditure.project_id == existing.id, Expenditure.external_record_id == f"EXP-{ext_id}-{fy_label}")
    ):
        db.add(
            Expenditure(
                project_id=existing.id,
                scheme_id=scheme_obj.id,
                department_id=dept_obj.id,
                state_id=state_obj.id,
                district_id=district_obj.id if district_obj else None,
                financial_year_id=fy_obj.id,
                amount=expenditure,
                record_date=now.date(),
                expenditure_category="api_synced_expenditure",
                voucher_number=f"EXP-{ext_id[:36]}",
                source_id=source.id,
                external_record_id=f"EXP-{ext_id}-{fy_label}",
                raw_record_id=raw_record.id,
                source_url=source.base_url,
                fetched_at=now,
                last_synced_at=now,
            )
        )

    if phys_pct is not None and not db.scalar(
        select(ProjectProgress).where(ProjectProgress.project_id == existing.id)
    ):
        db.add(
            ProjectProgress(
                project_id=existing.id,
                reported_date=now.date(),
                physical_progress_pct=phys_pct,
                stage_summary=f"Official physical progress synced from {source.code}.",
                reporting_agency=source.name,
                source_id=source.id,
                external_record_id=f"PROG-{ext_id}",
                raw_record_id=raw_record.id,
                source_url=source.base_url,
                fetched_at=now,
                last_synced_at=now,
            )
        )

    db.flush()
    return outcome


async def sync_live_open_public_feeds(db: Session) -> dict[str, Any]:
    """Fetch live keyless public datasets from data.gov.in and World Bank India API and persist catalog + documents."""
    now = datetime.now(UTC)
    ogd_source = db.scalar(select(GovernmentSource).where(GovernmentSource.code == "DATA_GOV_IN"))
    if not ogd_source:
        return {"status": "skipped", "reason": "DATA_GOV_IN source missing"}

    ogd_items = await fetch_live_ogd_catalog(limit_per_query=4)
    wb_items = await fetch_live_worldbank_india_fiscal()

    fetched = len(ogd_items) + len(wb_items)
    inserted = 0
    updated = 0
    discovered_api_ids: list[str] = []

    for item in ogd_items:
        ext_id = f"OGD-CAT-{item['resource_id']}"
        phash = _payload_hash(item)
        existing_raw = db.scalar(
            select(RawApiRecord).where(
                RawApiRecord.source_id == ogd_source.id,
                RawApiRecord.external_record_id == ext_id,
            )
        )
        if not existing_raw:
            db.add(
                RawApiRecord(
                    source_id=ogd_source.id,
                    external_record_id=ext_id,
                    endpoint_url=OGD_CATALOG_URL,
                    payload_hash=phash,
                    raw_payload=item,
                    fetched_at=now,
                )
            )
            inserted += 1
        elif existing_raw.payload_hash != phash:
            existing_raw.payload_hash = phash
            existing_raw.raw_payload = item
            existing_raw.fetched_at = now
            updated += 1

        if item.get("is_api_available"):
            discovered_api_ids.append(item["resource_id"])

        doc_exists = db.scalar(
            select(Document).where(Document.source_url == item["portal_url"])
        )
        if not doc_exists:
            ministry = ", ".join(item.get("ministry_department") or item.get("state_department") or ["Government of India"])
            excerpt = (
                f"Official data.gov.in Dataset ({item['govt_type']}): {item['title']}. "
                f"Ministry/Dept: {ministry}. Resource UUID: {item['resource_id']}. "
                f"API Available: {'Yes' if item['is_api_available'] else 'CSV Download on OGD Portal'}."
            )
            doc = register_approved_document(
                db,
                title=f"[OGD Live] {item['title'][:220]}",
                document_type="official_dataset_catalog",
                file_url=item["datafile_url"] or item["portal_url"],
                mime_type="text/csv" if item["datafile_url"] else "text/html",
                source_url=item["portal_url"],
                extracted_text=excerpt,
            )
            doc.source_id = ogd_source.id

    for wb in wb_items:
        ext_id = wb["id"]
        phash = _payload_hash(wb)
        existing_raw = db.scalar(
            select(RawApiRecord).where(
                RawApiRecord.source_id == ogd_source.id,
                RawApiRecord.external_record_id == ext_id,
            )
        )
        if not existing_raw:
            db.add(
                RawApiRecord(
                    source_id=ogd_source.id,
                    external_record_id=ext_id,
                    endpoint_url=wb["source_url"],
                    payload_hash=phash,
                    raw_payload=wb,
                    fetched_at=now,
                )
            )
            inserted += 1
        elif existing_raw.payload_hash != phash:
            existing_raw.payload_hash = phash
            existing_raw.raw_payload = wb
            existing_raw.fetched_at = now
            updated += 1

        doc_exists = db.scalar(select(Document).where(Document.source_url == wb["source_url"]))
        if not doc_exists:
            obs_text = "; ".join(
                f"{o['year']}: ₹{float(o['value_inr']) / 1e12:,.2f} Lakh Cr"
                for o in wb["observations"][:4]
            )
            doc = register_approved_document(
                db,
                title=f"[World Bank Live] {wb['title'][:210]}",
                document_type="fiscal_macro_indicator",
                file_url=wb["source_url"],
                mime_type="application/json",
                source_url=wb["source_url"],
                extracted_text=f"Live World Bank Open Data for India ({wb['indicator_code']}): {obs_text}.",
            )
            doc.source_id = ogd_source.id

    ogd_connector = db.scalar(select(ApiConnector).where(ApiConnector.source_id == ogd_source.id))
    if ogd_connector and discovered_api_ids:
        cfg = dict(ogd_connector.config_json or {})
        cfg["discovered_resource_ids"] = discovered_api_ids[:15]
        ogd_connector.config_json = cfg
        ogd_connector.last_run_status = "success" if fetched > 0 else "skipped"
        ogd_connector.last_run_at = now

    if fetched > 0:
        ogd_source.last_synced_at = now
        db.add(
            SyncHistory(
                source_id=ogd_source.id,
                connector_id=ogd_connector.id if ogd_connector else None,
                status="success",
                records_fetched=fetched,
                records_inserted=inserted,
                records_updated=updated,
                records_failed=0,
                started_at=now,
                completed_at=datetime.now(UTC),
            )
        )

    db.commit()
    return {
        "status": "success" if fetched > 0 else "skipped",
        "ogd_catalog_datasets": len(ogd_items),
        "worldbank_indicators": len(wb_items),
        "discovered_api_resource_ids": discovered_api_ids[:15],
        "records_fetched": fetched,
        "records_inserted": inserted,
        "records_updated": updated,
    }


async def _cli_main() -> None:
    with SessionLocal() as db:
        res = await sync_live_open_public_feeds(db)
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    import asyncio

    asyncio.run(_cli_main())
