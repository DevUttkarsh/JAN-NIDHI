# JAN NIDHI
**Every Rupee Accounted For. Every Project Visible.**

JAN NIDHI is an independent, API-first, data-driven, AI-enabled **National Government Fund Tracking & Accountability Platform** for India.

## Core Principles
- **Read-Only Public Transparency**: JAN NIDHI collects, normalizes, and presents official public data. It never allocates, sanctions, releases, transfers, or modifies government records.
- **Separated Financial Categories**: Budget Allocations, Financial Sanctions, Fund Releases, Recorded Expenditure, Adjustments, and Unspent Released Balances are tracked separately and never arbitrarily merged.
- **Physical vs. Financial Separation**: Official physical progress is tracked independently from financial utilization.
- **Honest Geographical Coverage**: Supports India → State/UT (all 28 States + 8 UTs) → District → Block/City → Municipality/Panchayat → Department → Scheme → Project, clearly marking unintegrated jurisdictions as `Not integrated`.

## Architecture
- **Frontend (`frontend/`)**: Next.js App Router, React, TypeScript, Tailwind CSS, Recharts, Leaflet, TanStack Query, React Hook Form + Zod.
  - **Public Citizen Portal**: 17 routes (`/`, `/dashboard`, `/states`, `/departments`, `/schemes`, `/projects`, `/fund-tracker`, `/expenditure-tracker`, `/contractors`, `/progress`, `/analytics`, `/map`, `/documents`, `/data-sources`, `/data-coverage`, `/feedback`, `/about`).
  - **Administrative Portal**: `/admin` & `/admin/login` (19 modules, 4-role RBAC, immutable audit logs).
  - **JAN NIDHI AI Assistant**: `/assistant` & global floating chat widget (English & Hindi, SQL + RAG + Speech input/output).
- **Backend (`backend/`)**: Python 3.12+, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL (+ optional PostGIS & pgvector), Celery + Redis, HTTPX connectors (`data.gov.in`, `PFMS`, `PAIMANA`, State `IFMS`, `eGramSwaraj`).

## Local Development (Docker Compose)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API & Swagger Docs: `http://localhost:8000/api/v1/docs`

## Deployment on Render
1. Push this repository to GitHub.
2. In Render Dashboard, select **New → Blueprint** and connect the repository (`render.yaml` is included at the root).
3. Render provisions `jannidhi-postgres`, `jannidhi-redis`, `jannidhi-backend`, `jannidhi-worker`, `jannidhi-sync-cron`, and `jannidhi-frontend`.
4. Set optional secrets in Render (`DATA_GOV_API_KEY`, `OPENAI_API_KEY`, `ADMIN_BOOTSTRAP_PASSWORD`, etc.) and verify `/api/v1/health`.
