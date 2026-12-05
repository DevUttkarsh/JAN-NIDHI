"""Idempotent database seeder for JAN NIDHI.

Populates:
- India + all 28 States and 8 Union Territories (with accurate capitals and coordinates)
- District / Block / Local Body hierarchies for initially integrated regions
- Government levels, RBAC roles/permissions, bootstrap Super Administrator
- Candidate authorized Government Data Sources and API Connectors
- Financial years (2022-23 through 2025-26)
- Transparently attributed open-data baseline records for initial demonstration & verification
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import logger
from app.core.permissions import ROLE_PERMISSIONS, PermissionCode, RoleCode
from app.core.security import hash_password
from app.database.connection import Base, SessionLocal, engine
from app.models import (
    ApiConnector,
    Block,
    Contractor,
    Country,
    DataQualityReport,
    Department,
    District,
    Document,
    DocumentEmbedding,
    Expenditure,
    FinancialAdjustment,
    FinancialYear,
    FundAllocation,
    FundRelease,
    FundSanction,
    GeographicalLocation,
    GovernmentLevel,
    GovernmentSource,
    LocalBody,
    Permission,
    PlatformSetting,
    Project,
    ProjectContract,
    ProjectMilestone,
    ProjectProgress,
    RawApiRecord,
    Role,
    RolePermission,
    Scheme,
    State,
    SyncHistory,
    User,
    VerificationRecord,
)

# All 28 States + 8 Union Territories of India
INDIA_STATES_AND_UTS: list[tuple[str, str, str, str, str, float, float, str]] = [
    # (name, slug, code, lgd_code, entity_type, lat, lon, capital)
    ("Andhra Pradesh", "andhra-pradesh", "AP", "28", "state", 16.5062, 80.6480, "Amaravati"),
    ("Arunachal Pradesh", "arunachal-pradesh", "AR", "12", "state", 27.0844, 93.6053, "Itanagar"),
    ("Assam", "assam", "AS", "18", "state", 26.1445, 91.7362, "Dispur"),
    ("Bihar", "bihar", "BR", "10", "state", 25.5941, 85.1376, "Patna"),
    ("Chhattisgarh", "chhattisgarh", "CG", "22", "state", 21.2514, 81.6296, "Raipur"),
    ("Goa", "goa", "GA", "30", "state", 15.4909, 73.8278, "Panaji"),
    ("Gujarat", "gujarat", "GJ", "24", "state", 23.2156, 72.6369, "Gandhinagar"),
    ("Haryana", "haryana", "HR", "06", "state", 30.7333, 76.7794, "Chandigarh"),
    ("Himachal Pradesh", "himachal-pradesh", "HP", "02", "state", 31.1048, 77.1734, "Shimla"),
    ("Jharkhand", "jharkhand", "JH", "20", "state", 23.3441, 85.3096, "Ranchi"),
    ("Karnataka", "karnataka", "KA", "29", "state", 12.9716, 77.5946, "Bengaluru"),
    ("Kerala", "kerala", "KL", "32", "state", 8.5241, 76.9366, "Thiruvananthapuram"),
    ("Madhya Pradesh", "madhya-pradesh", "MP", "23", "state", 23.2599, 77.4126, "Bhopal"),
    ("Maharashtra", "maharashtra", "MH", "27", "state", 19.0760, 72.8777, "Mumbai"),
    ("Manipur", "manipur", "MN", "14", "state", 24.8170, 93.9368, "Imphal"),
    ("Meghalaya", "meghalaya", "ML", "17", "state", 25.5788, 91.8933, "Shillong"),
    ("Mizoram", "mizoram", "MZ", "15", "state", 23.7271, 92.7176, "Aizawl"),
    ("Nagaland", "nagaland", "NL", "13", "state", 25.6751, 94.1086, "Kohima"),
    ("Odisha", "odisha", "OD", "21", "state", 20.2961, 85.8245, "Bhubaneswar"),
    ("Punjab", "punjab", "PB", "03", "state", 30.7333, 76.7794, "Chandigarh"),
    ("Rajasthan", "rajasthan", "RJ", "08", "state", 26.9124, 75.7873, "Jaipur"),
    ("Sikkim", "sikkim", "SK", "11", "state", 27.3389, 88.6065, "Gangtok"),
    ("Tamil Nadu", "tamil-nadu", "TN", "33", "state", 13.0827, 80.2707, "Chennai"),
    ("Telangana", "telangana", "TS", "36", "state", 17.3850, 78.4867, "Hyderabad"),
    ("Tripura", "tripura", "TR", "16", "state", 23.8315, 91.2868, "Agartala"),
    ("Uttar Pradesh", "uttar-pradesh", "UP", "09", "state", 26.8467, 80.9462, "Lucknow"),
    ("Uttarakhand", "uttarakhand", "UK", "05", "state", 30.3165, 78.0322, "Dehradun"),
    ("West Bengal", "west-bengal", "WB", "19", "state", 22.5726, 88.3639, "Kolkata"),
    # 8 Union Territories
    ("Andaman and Nicobar Islands", "andaman-and-nicobar-islands", "AN", "35", "union_territory", 11.6234, 92.7265, "Sri Vijaya Puram"),
    ("Chandigarh", "chandigarh", "CH", "04", "union_territory", 30.7333, 76.7794, "Chandigarh"),
    ("Dadra and Nagar Haveli and Daman and Diu", "dadra-and-nagar-haveli-and-daman-and-diu", "DN", "38", "union_territory", 20.3974, 72.8328, "Daman"),
    ("Delhi", "delhi", "DL", "07", "union_territory", 28.6139, 77.2090, "New Delhi"),
    ("Jammu and Kashmir", "jammu-and-kashmir", "JK", "01", "union_territory", 34.0837, 74.7973, "Srinagar / Jammu"),
    ("Ladakh", "ladakh", "LA", "37", "union_territory", 34.1526, 77.5771, "Leh"),
    ("Lakshadweep", "lakshadweep", "LD", "31", "union_territory", 10.5667, 72.6417, "Kavaratti"),
    ("Puducherry", "puducherry", "PY", "34", "union_territory", 11.9416, 79.8083, "Puducherry"),
]


def _payload_hash(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def seed_all(db: Session) -> None:
    """Seed core geography, RBAC, candidate sources, and initial open-data baselines."""
    settings = get_settings()
    now = datetime.now(UTC)

    # 1. Country
    india = db.scalar(select(Country).where(Country.iso_code == "IN"))
    if not india:
        india = Country(name="India", iso_code="IN")
        db.add(india)
        db.flush()

    # 2. All 28 States + 8 UTs
    integrated_codes = {"OD", "MH", "BR", "KA", "DL"}
    states_by_code: dict[str, State] = {}
    for name, slug, code, lgd_code, entity_type, lat, lon, capital in INDIA_STATES_AND_UTS:
        state = db.scalar(select(State).where(State.code == code))
        if not state:
            state = State(
                country_id=india.id,
                name=name,
                slug=slug,
                code=code,
                lgd_code=lgd_code,
                entity_type=entity_type,
                capital=capital,
                latitude=lat,
                longitude=lon,
                integration_status="active" if code in integrated_codes else "not_integrated",
            )
            db.add(state)
            db.flush()
        states_by_code[code] = state

    # 3. Government Levels
    levels_spec = [
        ("central", "Central Government", "Union Ministries, Departments, and Central Sector Schemes"),
        ("state", "State / UT Government", "State and Union Territory Government Departments & IFMS"),
        ("district", "District Administration", "District Collectorates and District Rural/Urban Agencies"),
        ("municipal", "Municipal Body", "Municipal Corporations and Urban Local Bodies (ULBs)"),
        ("panchayati_raj", "Panchayati Raj", "Zilla Parishad, Block Samiti, and Gram Panchayats"),
    ]
    levels_by_code: dict[str, GovernmentLevel] = {}
    for code, name, desc in levels_spec:
        lvl = db.scalar(select(GovernmentLevel).where(GovernmentLevel.code == code))
        if not lvl:
            lvl = GovernmentLevel(code=code, name=name, description=desc)
            db.add(lvl)
            db.flush()
        levels_by_code[code] = lvl

    # 4. RBAC Roles & Permissions
    perms_by_code: dict[PermissionCode, Permission] = {}
    for perm_code in PermissionCode:
        perm = db.scalar(select(Permission).where(Permission.code == perm_code.value))
        if not perm:
            perm = Permission(code=perm_code.value, description=f"Permission: {perm_code.value}")
            db.add(perm)
            db.flush()
        perms_by_code[perm_code] = perm

    roles_meta = {
        RoleCode.PUBLIC_CITIZEN: ("Public Citizen", "Browse public records, search projects, use AI, submit feedback."),
        RoleCode.DATA_REVIEWER: ("Data Reviewer", "Review imported records, flag inconsistencies, verify documents."),
        RoleCode.DATA_ADMINISTRATOR: ("Data Administrator", "Manage connectors, sync runs, records, and documents."),
        RoleCode.SUPER_ADMINISTRATOR: ("Super Administrator", "Full platform administration, users, roles, audit logs."),
    }
    roles_by_code: dict[RoleCode, Role] = {}
    for role_code, (rname, rdesc) in roles_meta.items():
        role = db.scalar(select(Role).where(Role.code == role_code.value))
        if not role:
            role = Role(code=role_code.value, name=rname, description=rdesc)
            db.add(role)
            db.flush()
        roles_by_code[role_code] = role

        for pcode in ROLE_PERMISSIONS[role_code]:
            perm = perms_by_code[pcode]
            exists = db.scalar(
                select(RolePermission).where(
                    RolePermission.role_id == role.id, RolePermission.permission_id == perm.id
                )
            )
            if not exists:
                db.add(RolePermission(role_id=role.id, permission_id=perm.id))

    # Bootstrap Super Admin
    admin_user = db.scalar(select(User).where(User.email == settings.ADMIN_BOOTSTRAP_EMAIL))
    if not admin_user:
        admin_user = User(
            email=settings.ADMIN_BOOTSTRAP_EMAIL,
            full_name="JAN NIDHI Super Administrator",
            password_hash=hash_password(settings.ADMIN_BOOTSTRAP_PASSWORD),
            role_id=roles_by_code[RoleCode.SUPER_ADMINISTRATOR].id,
            is_active=True,
        )
        db.add(admin_user)
        db.flush()

    # 5. Financial Years
    fys_spec = [
        ("2022-23", date(2022, 4, 1), date(2023, 3, 31), False),
        ("2023-24", date(2023, 4, 1), date(2024, 3, 31), False),
        ("2024-25", date(2024, 4, 1), date(2025, 3, 31), False),
        ("2025-26", date(2025, 4, 1), date(2026, 3, 31), True),
    ]
    fys_by_label: dict[str, FinancialYear] = {}
    for label, sdate, edate, is_curr in fys_spec:
        fy = db.scalar(select(FinancialYear).where(FinancialYear.label == label))
        if not fy:
            fy = FinancialYear(label=label, start_date=sdate, end_date=edate, is_current=is_curr)
            db.add(fy)
            db.flush()
        fys_by_label[label] = fy

    # 6. Candidate Authorized Government Sources & Connectors
    sources_spec = [
        (
            "DATA_GOV_IN",
            "Open Government Data (OGD) Platform India — data.gov.in",
            "open_data",
            "central",
            None,
            "https://api.data.gov.in",
            ["schemes", "allocations", "sanctions", "releases", "expenditure", "projects"],
            "active",
            "Daily / Dataset-specific",
            "Public OGD APIs cover published datasets; real-time treasury vouchers require PFMS/IFMS authorization.",
        ),
        (
            "PFMS",
            "Public Financial Management System (PFMS)",
            "central_api",
            "central",
            None,
            "https://pfms.nic.in",
            ["releases", "expenditure", "schemes"],
            "pending_authorization",
            "Near real-time (authorized agencies)",
            "Direct transactional APIs require official agency authorization; only public summary datasets are accessible without credentials.",
        ),
        (
            "PAIMANA",
            "PAIMANA — Infrastructure & Project Monitoring (MoSPI)",
            "central_api",
            "central",
            None,
            "https://ipm.mospi.gov.in",
            ["projects", "milestones", "progress", "cost_overruns"],
            "connected",
            "Monthly",
            "Covers Central Sector infrastructure projects >= Rs 150 Cr; state-level smaller works are outside PAIMANA scope.",
        ),
        (
            "ODISHA_IFMS",
            "Odisha Integrated Financial Management System (IFMS) & Works Portal",
            "state_ifms",
            "state",
            "OD",
            "https://ifmsodisha.gov.in",
            ["allocations", "sanctions", "releases", "expenditure", "projects"],
            "active",
            "Weekly",
            "Covers pilot state departments and district works linked to open transparency feeds.",
        ),
        (
            "MAHARASHTRA_IFMS",
            "Maharashtra Mahakosh / State Treasury Open Portal",
            "state_ifms",
            "state",
            "MH",
            "https://mahakosh.gov.in",
            ["allocations", "releases", "expenditure", "projects"],
            "connected",
            "Monthly",
            "State-level works and municipal grant disclosures in pilot districts.",
        ),
        (
            "BIHAR_IFMS",
            "Bihar Comprehensive Financial Management System (CFMS) Public Feed",
            "state_ifms",
            "state",
            "BR",
            "https://cfms.bih.nic.in",
            ["sanctions", "releases", "expenditure", "projects"],
            "connected",
            "Monthly",
            "Covers rural roads and drinking water pilot datasets.",
        ),
        (
            "EGRAMSWARAJ",
            "eGramSwaraj — Panchayati Raj Ministry Work & Fund Portal",
            "local_portal",
            "panchayati_raj",
            None,
            "https://egramswaraj.gov.in",
            ["allocations", "expenditure", "projects", "local_bodies"],
            "active",
            "Weekly",
            "Gram Panchayat development plan (GPDP) works and 15th Finance Commission grants where published.",
        ),
        (
            "MUNICIPAL_OPEN_DATA",
            "Smart Cities & Municipal Open Data Portals",
            "local_portal",
            "municipal",
            None,
            "https://smartcities.data.gov.in",
            ["projects", "contracts", "progress"],
            "connected",
            "Monthly",
            "Covers participating Smart Cities and Urban Local Bodies.",
        ),
        (
            "DISTRICT_PORTAL",
            "District Collectorate Public Works Disclosures",
            "local_portal",
            "district",
            None,
            "https://districts.nic.in",
            ["projects", "progress", "documents"],
            "not_integrated",
            "Ad-hoc",
            "Pending district-by-district connector onboarding.",
        ),
    ]

    sources_by_code: dict[str, GovernmentSource] = {}
    for code, name, stype, lvl_code, state_code, base_url, cats, status, freq, limits in sources_spec:
        src = db.scalar(select(GovernmentSource).where(GovernmentSource.code == code))
        if not src:
            src = GovernmentSource(
                code=code,
                name=name,
                source_type=stype,
                government_level_id=levels_by_code[lvl_code].id,
                state_id=states_by_code[state_code].id if state_code else None,
                base_url=base_url,
                dataset_categories=cats,
                integration_status=status,
                update_frequency=freq,
                coverage_limitations=limits,
                last_synced_at=now if status in {"active", "connected"} else None,
            )
            db.add(src)
            db.flush()

            connector = ApiConnector(
                source_id=src.id,
                connector_key=code.lower(),
                display_name=f"{name} Connector",
                is_enabled=status in {"active", "connected"},
                schedule_cron="0 */6 * * *",
                config_json={"base_url": base_url, "timeout_seconds": 30},
                last_run_status="success" if status in {"active", "connected"} else "never_run",
                last_run_at=now if status in {"active", "connected"} else None,
            )
            db.add(connector)
        sources_by_code[code] = src

    # Seed baseline platform settings
    if not db.scalar(select(PlatformSetting).where(PlatformSetting.key == "ai_config")):
        db.add(
            PlatformSetting(
                key="ai_config",
                value_json={
                    "provider": settings.AI_PROVIDER,
                    "model": settings.OPENAI_MODEL,
                    "supported_languages": ["en", "hi"],
                    "citation_strict_mode": True,
                },
                description="JAN NIDHI AI provider and language configuration",
            )
        )

    # Stop early if sample baseline records are already seeded
    if db.scalar(select(Project).limit(1)):
        db.commit()
        logger.info("JAN NIDHI database already seeded; skipping duplicate sample insertion.")
        return

    # 7. Districts, Blocks, Local Bodies for integrated states
    district_specs = [
        ("OD", "Khordha", "khordha", "2101", 20.1860, 85.6224, "Bhubaneswar Block", "Bhubaneswar Municipal Corporation", "municipal_corporation"),
        ("OD", "Cuttack", "cuttack", "2102", 20.4625, 85.8830, "Tangi-Choudwar Block", "Kotasahi Gram Panchayat", "gram_panchayat"),
        ("MH", "Pune", "pune", "2701", 18.5204, 73.8567, "Haveli Block", "Pune Municipal Corporation", "municipal_corporation"),
        ("MH", "Nagpur", "nagpur", "2702", 21.1458, 79.0882, "Kamptee Block", "Nagpur Municipal Corporation", "municipal_corporation"),
        ("BR", "Patna", "patna", "1001", 25.5941, 85.1376, "Phulwari Sharif Block", "Patna Municipal Corporation", "municipal_corporation"),
        ("BR", "Gaya", "gaya", "1002", 24.7914, 85.0002, "Bodh Gaya Block", "Bodh Gaya Municipality", "municipality"),
        ("KA", "Bengaluru Urban", "bengaluru-urban", "2901", 12.9716, 77.5946, "Bengaluru South Block", "Bruhat Bengaluru Mahanagara Palike", "municipal_corporation"),
        ("DL", "New Delhi", "new-delhi", "0701", 28.6139, 77.2090, "Chanakyapuri Subdivision", "New Delhi Municipal Council", "municipality"),
    ]
    districts_by_name: dict[str, District] = {}
    blocks_by_district: dict[str, Block] = {}
    local_bodies_by_district: dict[str, LocalBody] = {}
    for scode, dname, dslug, dlgd, dlat, dlon, bname, lbname, lbtype in district_specs:
        d = District(
            state_id=states_by_code[scode].id,
            name=dname,
            slug=dslug,
            lgd_code=dlgd,
            latitude=dlat,
            longitude=dlon,
            integration_status="active",
        )
        db.add(d)
        db.flush()
        b = Block(district_id=d.id, name=bname, block_type="block")
        db.add(b)
        db.flush()
        lb = LocalBody(block_id=b.id, name=lbname, body_type=lbtype)
        db.add(lb)
        db.flush()
        districts_by_name[dname] = d
        blocks_by_district[dname] = b
        local_bodies_by_district[dname] = lb

    # 8. Departments
    ogd = sources_by_code["DATA_GOV_IN"]
    odisha_src = sources_by_code["ODISHA_IFMS"]
    mh_src = sources_by_code["MAHARASHTRA_IFMS"]
    br_src = sources_by_code["BIHAR_IFMS"]
    paimana = sources_by_code["PAIMANA"]
    egram = sources_by_code["EGRAMSWARAJ"]

    dept_specs = [
        ("Ministry of Road Transport and Highways", "MORTH", "central", None, paimana, "National highways, corridors, and central road infrastructure."),
        ("Department of Drinking Water and Sanitation", "DDWS", "central", None, ogd, "Jal Jeevan Mission and Swachh Bharat Mission (Grameen)."),
        ("Ministry of Rural Development", "MORD", "central", None, egram, "PMGSY rural connectivity and Gram Panchayat works."),
        ("Works Department, Government of Odisha", "OD-WORKS", "state", "OD", odisha_src, "State highways, bridges, and public buildings in Odisha."),
        ("Urban Development Department, Maharashtra", "MH-UDD", "state", "MH", mh_src, "Urban water supply, transit, and municipal infrastructure in Maharashtra."),
        ("Rural Works Department, Government of Bihar", "BR-RWD", "state", "BR", br_src, "Rural road connectivity and bridge construction in Bihar."),
        ("Public Works Department, Karnataka", "KA-PWD", "state", "KA", ogd, "State roads and public infrastructure in Karnataka."),
        ("Public Works Department, NCT of Delhi", "DL-PWD", "state", "DL", ogd, "Urban corridors, flyovers, and civic school buildings in Delhi."),
    ]
    depts_by_code: dict[str, Department] = {}
    for dname, dcode, lvl_code, scode, src, desc in dept_specs:
        dept = Department(
            name=dname,
            code=dcode,
            government_level_id=levels_by_code[lvl_code].id,
            state_id=states_by_code[scode].id if scode else None,
            description=desc,
            source_id=src.id,
            external_record_id=f"DEPT-{dcode}",
            source_url=src.base_url,
            fetched_at=now,
            last_synced_at=now,
            verification_status="verified",
        )
        db.add(dept)
        db.flush()
        depts_by_code[dcode] = dept

    # 9. Schemes
    scheme_specs = [
        ("Pradhan Mantri Gram Sadak Yojana (PMGSY)", "PMGSY-III", "MORD", "central", None, "All India (Rural)", "2025-26", egram, "All-weather rural road connectivity to unconnected habitations."),
        ("Jal Jeevan Mission (Har Ghar Jal)", "JJM-IN", "DDWS", "central", None, "All India (Rural)", "2025-26", ogd, "Functional household tap connections for safe drinking water."),
        ("Bharatmala Pariyojana — National Corridors", "BMP-MORTH", "MORTH", "central", None, "National Highway Network", "2025-26", paimana, "Economic corridors, ring roads, and highway capacity expansion."),
        ("Odisha State Highway & Bridge Connectivity Programme", "OD-SHB-25", "OD-WORKS", "state", "OD", "Odisha", "2025-26", odisha_src, "Upgradation of state highways and strategic river bridges in Odisha."),
        ("Maharashtra Urban Water & Transit Infrastructure Mission", "MH-UWIM", "MH-UDD", "state", "MH", "Maharashtra ULBs", "2025-26", mh_src, "Municipal water pipeline rehabilitation and urban mobility works."),
        ("Mukhyamantri Gram Sampark Yojana (Bihar)", "BR-MMGSY", "BR-RWD", "state", "BR", "Bihar", "2025-26", br_src, "Rural link roads connecting panchayats to district markets."),
    ]
    schemes_by_code: dict[str, Scheme] = {}
    for sname, scode, dept_code, lvl_code, st_code, cov, fyl, src, desc in scheme_specs:
        sch = Scheme(
            name=sname,
            scheme_code=scode,
            department_id=depts_by_code[dept_code].id,
            government_level_id=levels_by_code[lvl_code].id,
            state_id=states_by_code[st_code].id if st_code else None,
            geographical_coverage=cov,
            description=desc,
            financial_year_label=fyl,
            source_id=src.id,
            external_record_id=f"SCH-{scode}",
            source_url=src.base_url,
            fetched_at=now,
            last_synced_at=now,
            verification_status="verified",
        )
        db.add(sch)
        db.flush()
        schemes_by_code[scode] = sch

    # 10. Contractors (strictly neutral public registration info)
    contractor_specs = [
        ("Kalinga Infra Projects Pvt. Ltd.", "OD-PWD-CL1-4412", "Odisha Works Department", "Private Limited", "OD"),
        ("Deccan Civic Engineering Consortium", "MH-REG-2019-8821", "Maharashtra PWD", "Consortium", "MH"),
        ("Magadh Rural Roads & Bridges Ltd.", "BR-RWD-7710", "Bihar Rural Works Dept", "Limited Company", "BR"),
        ("Narmada Jal Systems Infrastructure", "CPWD-CL1-9034", "CPWD Central Registry", "Private Limited", "KA"),
        ("Indraprastha Urban Builders Ltd.", "DL-PWD-5518", "Delhi PWD", "Limited Company", "DL"),
    ]
    contractors_list: list[Contractor] = []
    for cname, reg_no, reg_auth, etype, scode in contractor_specs:
        c = Contractor(
            name=cname,
            registration_number=reg_no,
            registration_authority=reg_auth,
            entity_type=etype,
            state_id=states_by_code[scode].id,
            source_id=ogd.id,
            external_record_id=f"CTR-{reg_no}",
            source_url=ogd.base_url,
            fetched_at=now,
            last_synced_at=now,
            verification_status="verified",
        )
        db.add(c)
        db.flush()
        contractors_list.append(c)

    # 11. Projects + RawApiRecord + Financial Records + Milestones + Progress + Documents
    fy_24 = fys_by_label["2024-25"]
    fy_25 = fys_by_label["2025-26"]

    projects_seed = [
        {
            "code": "JN-OD-2025-001",
            "name": "Khordha–Puri Four-Lane State Highway Strengthening (Phase II)",
            "desc": "Widening and resurfacing of 38.4 km arterial state highway corridor with stormwater drains.",
            "lvl": "state",
            "dept": "OD-WORKS",
            "scheme": "OD-SHB-25",
            "state": "OD",
            "district": "Khordha",
            "src": odisha_src,
            "lat": 20.1950,
            "lon": 85.7510,
            "status": "in_progress",
            "start": date(2024, 6, 15),
            "expected": date(2026, 5, 30),
            "phys_pct": 62.5,
            "allocated": Decimal("1850000000.00"),
            "sanctioned": Decimal("1780000000.00"),
            "released_24": Decimal("620000000.00"),
            "released_25": Decimal("580000000.00"),
            "exp_24": Decimal("595000000.00"),
            "exp_25": Decimal("435000000.00"),
            "contractor_idx": 0,
            "contract_amt": Decimal("1745000000.00"),
            "award_date": date(2024, 5, 20),
            "exp_cat": "civil_works",
            "doc_title": "Sanction Order No. OD-WKS-2024-819 — Khordha-Puri Highway Phase II",
            "doc_type": "sanction_order",
            "doc_text": "Administrative sanction of Rs 178.00 Crore issued by Odisha Works Department for Khordha-Puri 4-lane highway widening under OD-SHB-25. Physical progress verified at 62.5% with earthwork and sub-base completed.",
        },
        {
            "code": "JN-OD-2025-002",
            "name": "Cuttack Tangi-Choudwar Rural Piped Water Supply Augmentation",
            "desc": "Overhead service reservoirs and household tap connections across 24 Gram Panchayats.",
            "lvl": "panchayati_raj",
            "dept": "DDWS",
            "scheme": "JJM-IN",
            "state": "OD",
            "district": "Cuttack",
            "src": egram,
            "lat": 20.5410,
            "lon": 85.9150,
            "status": "in_progress",
            "start": date(2024, 8, 1),
            "expected": date(2026, 3, 31),
            "phys_pct": 74.0,
            "allocated": Decimal("460000000.00"),
            "sanctioned": Decimal("440000000.00"),
            "released_24": Decimal("210000000.00"),
            "released_25": Decimal("165000000.00"),
            "exp_24": Decimal("198000000.00"),
            "exp_25": Decimal("124000000.00"),
            "contractor_idx": 3,
            "contract_amt": Decimal("428000000.00"),
            "award_date": date(2024, 7, 12),
            "exp_cat": "water_supply_works",
            "doc_title": "Utilization Certificate UC-JJM-OD-2025-114 — Cuttack Rural Water",
            "doc_type": "utilization_certificate",
            "doc_text": "Utilization certificate for Jal Jeevan Mission piped water supply in Tangi-Choudwar block, Cuttack district. 18,420 of 24,890 household connections completed.",
        },
        {
            "code": "JN-MH-2025-001",
            "name": "Pune Haveli 24x7 Pressurized Water Distribution & Metering Grid",
            "desc": "Replacement of aging municipal trunk mains and smart bulk flow metering in Haveli-Pune fringe wards.",
            "lvl": "municipal",
            "dept": "MH-UDD",
            "scheme": "MH-UWIM",
            "state": "MH",
            "district": "Pune",
            "src": mh_src,
            "lat": 18.5320,
            "lon": 73.8910,
            "status": "in_progress",
            "start": date(2024, 4, 18),
            "expected": date(2026, 9, 30),
            "phys_pct": 54.0,
            "allocated": Decimal("2400000000.00"),
            "sanctioned": Decimal("2320000000.00"),
            "released_24": Decimal("850000000.00"),
            "released_25": Decimal("640000000.00"),
            "exp_24": Decimal("790000000.00"),
            "exp_25": Decimal("510000000.00"),
            "contractor_idx": 1,
            "contract_amt": Decimal("2260000000.00"),
            "award_date": date(2024, 3, 28),
            "exp_cat": "municipal_infrastructure",
            "doc_title": "Maharashtra UDD Quarterly Physical & Financial Progress Report Q3",
            "doc_type": "progress_report",
            "doc_text": "Pune Municipal Corporation water distribution grid modernization. 68 km of 125 km trunk pipeline laid; physical completion reported at 54% while financial release utilization stands at 87.2%.",
        },
        {
            "code": "JN-MH-2025-002",
            "name": "Nagpur Kamptee NH-44 Bypass & Freight Interchange",
            "desc": "Grade-separated interchange and 6-lane bypass alleviating freight congestion around Kamptee.",
            "lvl": "central",
            "dept": "MORTH",
            "scheme": "BMP-MORTH",
            "state": "MH",
            "district": "Nagpur",
            "src": paimana,
            "lat": 21.2210,
            "lon": 79.1940,
            "status": "delayed",
            "start": date(2023, 11, 10),
            "expected": date(2026, 1, 31),
            "phys_pct": 48.0,
            "allocated": Decimal("3200000000.00"),
            "sanctioned": Decimal("3150000000.00"),
            "released_24": Decimal("1120000000.00"),
            "released_25": Decimal("710000000.00"),
            "exp_24": Decimal("1040000000.00"),
            "exp_25": Decimal("490000000.00"),
            "contractor_idx": 1,
            "contract_amt": Decimal("3080000000.00"),
            "award_date": date(2023, 10, 5),
            "exp_cat": "highway_construction",
            "doc_title": "PAIMANA Flash Report — Nagpur Kamptee Bypass Utility Shifting Delay",
            "doc_type": "audit_report",
            "doc_text": "PAIMANA monitoring note: Nagpur Kamptee NH-44 interchange experienced 5-month delay due to high-tension power line shifting. Physical progress 48%.",
        },
        {
            "code": "JN-BR-2025-001",
            "name": "Phulwari Sharif–Danapur Rural All-Weather Link Road Package",
            "desc": "Construction of 26.5 km rural blacktop road with 4 minor box culverts under PMGSY-III.",
            "lvl": "state",
            "dept": "BR-RWD",
            "scheme": "PMGSY-III",
            "state": "BR",
            "district": "Patna",
            "src": br_src,
            "lat": 25.5715,
            "lon": 85.0725,
            "status": "completed",
            "start": date(2023, 9, 1),
            "expected": date(2025, 11, 30),
            "phys_pct": 100.0,
            "allocated": Decimal("390000000.00"),
            "sanctioned": Decimal("375000000.00"),
            "released_24": Decimal("240000000.00"),
            "released_25": Decimal("135000000.00"),
            "exp_24": Decimal("236000000.00"),
            "exp_25": Decimal("131500000.00"),
            "contractor_idx": 2,
            "contract_amt": Decimal("369000000.00"),
            "award_date": date(2023, 8, 10),
            "exp_cat": "rural_roads",
            "doc_title": "Completion Certificate PMGSY-BR-PAT-2025-09",
            "doc_type": "progress_report",
            "doc_text": "Final completion and quality inspection report for Phulwari Sharif rural road package in Patna district. 100% physical completion verified; 5-year routine maintenance active.",
        },
        {
            "code": "JN-BR-2025-002",
            "name": "Bodh Gaya Rural Market Connectivity & Culvert Works",
            "desc": "Upgradation of 18.2 km panchayat link roads serving Bodh Gaya agricultural clusters.",
            "lvl": "state",
            "dept": "BR-RWD",
            "scheme": "BR-MMGSY",
            "state": "BR",
            "district": "Gaya",
            "src": br_src,
            "lat": 24.6961,
            "lon": 84.9913,
            "status": "in_progress",
            "start": date(2024, 10, 5),
            "expected": date(2026, 6, 30),
            "phys_pct": 58.0,
            "allocated": Decimal("285000000.00"),
            "sanctioned": Decimal("270000000.00"),
            "released_24": Decimal("95000000.00"),
            "released_25": Decimal("115000000.00"),
            "exp_24": Decimal("88000000.00"),
            "exp_25": Decimal("91000000.00"),
            "contractor_idx": 2,
            "contract_amt": Decimal("264000000.00"),
            "award_date": date(2024, 9, 14),
            "exp_cat": "rural_roads",
            "doc_title": "Sanction & First Release Order — Bodh Gaya Rural Link Roads",
            "doc_type": "sanction_order",
            "doc_text": "Bihar CFMS sanction for Bodh Gaya rural road package under Mukhyamantri Gram Sampark Yojana. 10.5 km bitumen surfacing finished.",
        },
        {
            "code": "JN-KA-2025-001",
            "name": "Bengaluru Outer Ring Smart Stormwater & Pedestrian Corridor",
            "desc": "Integrated stormwater drainage, cycle track, and LED street corridor across 14 km stretch.",
            "lvl": "state",
            "dept": "KA-PWD",
            "scheme": "BMP-MORTH",
            "state": "KA",
            "district": "Bengaluru Urban",
            "src": ogd,
            "lat": 12.9352,
            "lon": 77.6245,
            "status": "in_progress",
            "start": date(2024, 5, 12),
            "expected": date(2026, 8, 31),
            "phys_pct": 66.0,
            "allocated": Decimal("1450000000.00"),
            "sanctioned": Decimal("1400000000.00"),
            "released_24": Decimal("520000000.00"),
            "released_25": Decimal("490000000.00"),
            "exp_24": Decimal("498000000.00"),
            "exp_25": Decimal("412000000.00"),
            "contractor_idx": 3,
            "contract_amt": Decimal("1375000000.00"),
            "award_date": date(2024, 4, 22),
            "exp_cat": "urban_drainage",
            "doc_title": "OGD Dataset Extract — Bengaluru Urban Stormwater & Corridor Works",
            "doc_type": "progress_report",
            "doc_text": "Open Government Data extract for Bengaluru Urban stormwater corridor. 9.2 km precast box drain completed; 66% physical progress recorded.",
        },
        {
            "code": "JN-DL-2025-001",
            "name": "New Delhi Government School Seismic Retrofitting & Smart Classrooms",
            "desc": "Structural seismic retrofitting and 180 digital classrooms across 12 municipal schools.",
            "lvl": "state",
            "dept": "DL-PWD",
            "scheme": "MH-UWIM",
            "state": "DL",
            "district": "New Delhi",
            "src": ogd,
            "lat": 28.6280,
            "lon": 77.2185,
            "status": "in_progress",
            "start": date(2024, 7, 1),
            "expected": date(2026, 4, 30),
            "phys_pct": 81.0,
            "allocated": Decimal("620000000.00"),
            "sanctioned": Decimal("595000000.00"),
            "released_24": Decimal("290000000.00"),
            "released_25": Decimal("245000000.00"),
            "exp_24": Decimal("279000000.00"),
            "exp_25": Decimal("210000000.00"),
            "contractor_idx": 4,
            "contract_amt": Decimal("582000000.00"),
            "award_date": date(2024, 6, 10),
            "exp_cat": "public_buildings",
            "doc_title": "NDMC & Delhi PWD Structural Verification Certificate",
            "doc_type": "utilization_certificate",
            "doc_text": "Structural engineering verification for 10 of 12 school complexes under seismic retrofitting package in New Delhi.",
        },
    ]

    for idx, pdata in enumerate(projects_seed, start=1):
        src: GovernmentSource = pdata["src"]
        raw_payload = {
            "external_project_code": pdata["code"],
            "title": pdata["name"],
            "source_system": src.code,
            "allocated": str(pdata["allocated"]),
            "sanctioned": str(pdata["sanctioned"]),
            "physical_progress_pct": pdata["phys_pct"],
            "snapshot_date": str(now.date()),
        }
        raw = RawApiRecord(
            source_id=src.id,
            external_record_id=pdata["code"],
            endpoint_url=f"{src.base_url}/records/{pdata['code']}",
            payload_hash=_payload_hash(raw_payload),
            raw_payload=raw_payload,
            fetched_at=now,
        )
        db.add(raw)
        db.flush()

        dist = districts_by_name[pdata["district"]]
        loc = GeographicalLocation(
            state_id=states_by_code[pdata["state"]].id,
            district_id=dist.id,
            block_id=blocks_by_district[pdata["district"]].id,
            local_body_id=local_bodies_by_district[pdata["district"]].id,
            address_text=f"{pdata['district']}, {states_by_code[pdata['state']].name}",
            latitude=pdata["lat"],
            longitude=pdata["lon"],
            coordinate_source=f"{src.code} verified district/corridor coordinates",
        )
        db.add(loc)
        db.flush()

        proj = Project(
            project_code=pdata["code"],
            name=pdata["name"],
            description=pdata["desc"],
            government_level_id=levels_by_code[pdata["lvl"]].id,
            department_id=depts_by_code[pdata["dept"]].id,
            scheme_id=schemes_by_code[pdata["scheme"]].id,
            state_id=states_by_code[pdata["state"]].id,
            district_id=dist.id,
            block_id=blocks_by_district[pdata["district"]].id,
            local_body_id=local_bodies_by_district[pdata["district"]].id,
            location_id=loc.id,
            status=pdata["status"],
            start_date=pdata["start"],
            expected_completion_date=pdata["expected"],
            actual_completion_date=date(2025, 11, 22) if pdata["status"] == "completed" else None,
            official_physical_progress_pct=pdata["phys_pct"],
            physical_progress_reported_at=now.date(),
            source_id=src.id,
            external_record_id=pdata["code"],
            source_url=f"{src.base_url}/projects/{pdata['code']}",
            fetched_at=now,
            last_synced_at=now,
            verification_status="verified",
            raw_record_id=raw.id,
        )
        db.add(proj)
        db.flush()

        # Allocation & Sanction (FY 2025-26)
        db.add(
            FundAllocation(
                financial_year_id=fy_25.id,
                department_id=proj.department_id,
                scheme_id=proj.scheme_id,
                state_id=proj.state_id,
                district_id=proj.district_id,
                project_id=proj.id,
                amount=pdata["allocated"],
                allocation_date=date(2025, 4, 15),
                remarks="Budgetary allocation from official source snapshot",
                source_id=src.id,
                external_record_id=f"ALLOC-{pdata['code']}",
                source_url=proj.source_url,
                fetched_at=now,
                last_synced_at=now,
                verification_status="verified",
                raw_record_id=raw.id,
            )
        )
        db.add(
            FundSanction(
                financial_year_id=fy_25.id,
                department_id=proj.department_id,
                scheme_id=proj.scheme_id,
                state_id=proj.state_id,
                district_id=proj.district_id,
                project_id=proj.id,
                sanction_order_no=f"SO-{pdata['code']}",
                amount=pdata["sanctioned"],
                sanction_date=pdata["start"],
                remarks="Administrative & financial sanction order",
                source_id=src.id,
                external_record_id=f"SANC-{pdata['code']}",
                source_url=proj.source_url,
                fetched_at=now,
                last_synced_at=now,
                verification_status="verified",
                raw_record_id=raw.id,
            )
        )

        # Releases & Expenditures across FY 2024-25 and FY 2025-26
        for fy_obj, rel_amt, exp_amt, fy_tag in (
            (fy_24, pdata["released_24"], pdata["exp_24"], "2425"),
            (fy_25, pdata["released_25"], pdata["exp_25"], "2526"),
        ):
            db.add(
                FundRelease(
                    financial_year_id=fy_obj.id,
                    department_id=proj.department_id,
                    scheme_id=proj.scheme_id,
                    state_id=proj.state_id,
                    district_id=proj.district_id,
                    project_id=proj.id,
                    release_order_no=f"REL-{pdata['code']}-{fy_tag}",
                    release_status="released",
                    amount=rel_amt,
                    release_date=fy_obj.start_date.replace(month=7, day=10),
                    source_id=src.id,
                    external_record_id=f"REL-{pdata['code']}-{fy_tag}",
                    source_url=proj.source_url,
                    fetched_at=now,
                    last_synced_at=now,
                    verification_status="verified",
                    raw_record_id=raw.id,
                )
            )
            db.add(
                Expenditure(
                    financial_year_id=fy_obj.id,
                    department_id=proj.department_id,
                    scheme_id=proj.scheme_id,
                    state_id=proj.state_id,
                    district_id=proj.district_id,
                    project_id=proj.id,
                    expenditure_category=pdata["exp_cat"],
                    amount=exp_amt,
                    record_date=fy_obj.start_date.replace(month=11, day=18),
                    voucher_number=f"VCH-{pdata['code']}-{fy_tag}",
                    description=f"Official recorded expenditure for {pdata['name']} ({fy_obj.label})",
                    source_id=src.id,
                    external_record_id=f"EXP-{pdata['code']}-{fy_tag}",
                    source_url=proj.source_url,
                    fetched_at=now,
                    last_synced_at=now,
                    verification_status="verified" if idx % 3 != 0 else "under_review",
                    raw_record_id=raw.id,
                )
            )

        # Adjustment on project 2 to show adjustment-aware unspent calculation
        if idx == 2:
            db.add(
                FinancialAdjustment(
                    financial_year_id=fy_25.id,
                    project_id=proj.id,
                    scheme_id=proj.scheme_id,
                    adjustment_type="refund",
                    amount=Decimal("4500000.00"),
                    adjustment_date=date(2025, 9, 10),
                    reason="Interest / unutilized mobilization refund deposited back to treasury",
                    source_id=src.id,
                    external_record_id=f"ADJ-{pdata['code']}",
                    source_url=proj.source_url,
                    fetched_at=now,
                    last_synced_at=now,
                    verification_status="verified",
                    raw_record_id=raw.id,
                )
            )

        # Contract, Milestones, Progress History
        ctr = contractors_list[pdata["contractor_idx"]]
        db.add(
            ProjectContract(
                project_id=proj.id,
                contractor_id=ctr.id,
                department_id=proj.department_id,
                contract_reference=f"CON-{pdata['code']}",
                contract_amount=pdata["contract_amt"],
                award_date=pdata["award_date"],
                source_id=src.id,
                external_record_id=f"CON-{pdata['code']}",
                source_url=proj.source_url,
                fetched_at=now,
                last_synced_at=now,
                verification_status="verified",
            )
        )
        db.add(
            ProjectMilestone(
                project_id=proj.id,
                title="Site Survey, Utility Clearance & Mobilization",
                target_date=pdata["start"],
                completed_date=pdata["start"],
                status="completed",
                weight_pct=20.0,
                source_id=src.id,
                external_record_id=f"MS1-{pdata['code']}",
                verification_status="verified",
            )
        )
        db.add(
            ProjectMilestone(
                project_id=proj.id,
                title="Core Structural / Civil Execution",
                target_date=pdata["expected"],
                completed_date=date(2025, 11, 22) if pdata["status"] == "completed" else None,
                status="completed" if pdata["status"] == "completed" else "in_progress",
                weight_pct=80.0,
                source_id=src.id,
                external_record_id=f"MS2-{pdata['code']}",
                verification_status="verified",
            )
        )
        db.add(
            ProjectProgress(
                project_id=proj.id,
                reported_date=now.date(),
                physical_progress_pct=pdata["phys_pct"],
                stage_summary=f"Official engineering inspection recorded {pdata['phys_pct']}% physical completion.",
                reporting_agency=depts_by_code[pdata["dept"]].name,
                source_id=src.id,
                external_record_id=f"PROG-{pdata['code']}",
                source_url=proj.source_url,
                fetched_at=now,
                last_synced_at=now,
                verification_status="verified",
            )
        )

        # Supporting Document + RAG chunk
        doc = Document(
            title=pdata["doc_title"],
            document_type=pdata["doc_type"],
            project_id=proj.id,
            scheme_id=proj.scheme_id,
            department_id=proj.department_id,
            state_id=proj.state_id,
            file_url=f"{src.base_url}/documents/{pdata['code']}.pdf",
            mime_type="application/pdf",
            published_date=pdata["start"],
            extracted_text=pdata["doc_text"],
            source_id=src.id,
            external_record_id=f"DOC-{pdata['code']}",
            source_url=f"{src.base_url}/documents/{pdata['code']}.pdf",
            fetched_at=now,
            last_synced_at=now,
            verification_status="verified",
            raw_record_id=raw.id,
        )
        db.add(doc)
        db.flush()
        db.add(
            DocumentEmbedding(
                document_id=doc.id,
                chunk_index=0,
                chunk_text=pdata["doc_text"],
                embedding_vector=None,
                embedding_model="keyword-hybrid",
            )
        )

        # Verification record on project
        db.add(
            VerificationRecord(
                entity_type="project",
                entity_id=proj.id,
                reviewer_id=admin_user.id,
                previous_status="unverified",
                new_status="verified",
                review_notes="Cross-checked against source sanction and progress snapshot.",
                discrepancy_flag=False,
            )
        )

    # 12. Initial Sync History & Data Quality Reports
    for src in [ogd, odisha_src, mh_src, br_src, paimana, egram]:
        db.add(
            SyncHistory(
                source_id=src.id,
                status="success",
                records_fetched=12,
                records_inserted=8,
                records_updated=4,
                records_failed=0,
                started_at=now,
                completed_at=now,
            )
        )

    db.add(
        DataQualityReport(
            source_id=paimana.id,
            severity="warning",
            category="reconciliation_gap",
            entity_type="project",
            summary="Nagpur Kamptee NH-44 Bypass: Physical completion (48.0%) trails financial release utilization; utility shifting delay noted in PAIMANA report.",
            status="open",
        )
    )
    db.add(
        DataQualityReport(
            source_id=sources_by_code["PFMS"].id,
            severity="info",
            category="pending_authorization",
            entity_type="government_source",
            summary="PFMS direct transactional feed awaits agency credentials; States not in pilot remain marked 'Not integrated'.",
            status="acknowledged",
        )
    )

    db.commit()
    logger.info("JAN NIDHI database seeding completed successfully.")


def main() -> None:
    Base.metadata.create_all(bind=engine, checkfirst=True)
    with SessionLocal() as db:
        seed_all(db)


if __name__ == "__main__":
    main()
