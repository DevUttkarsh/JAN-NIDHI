# JAN NIDHI
**Every Rupee Accounted For. Every Project Visible.**

JAN NIDHI is an independent, API-first, data-driven, AI-enabled **National Government Fund Tracking & Accountability Platform** for India.

## Core Principles
- **Read-Only Public Transparency**: JAN NIDHI collects, normalizes, and presents official public data. It never allocates, sanctions, releases, transfers, or modifies government records.
- **Separated Financial Categories**: Budget Allocations, Financial Sanctions, Fund Releases, Recorded Expenditure, Adjustments, and Unspent Released Balances are tracked separately and never arbitrarily merged.
- **Physical vs. Financial Separation**: Official physical progress is tracked independently from financial utilization.
- **Honest Geographical Coverage**: Supports India → State/UT (all 28 States + 8 UTs) → District → Block/City → Municipality/Panchayat → Department → Scheme → Project, clearly marking unintegrated jurisdictions as `Not integrated`.

## Architecture
- **Frontend (`frontend/`)**: Pure **HTML5, CSS3, and Vanilla ES6+ JavaScript** (no React/Next.js build step), Chart.js, Leaflet, and Lucide icons, with Light / Dark / System theme support, skeleton loaders, toast notifications, and responsive layouts for Laptop, Tablet, and Mobile/Android.
  - **Public Citizen Portal**: Home, National Dashboard, States & UTs, Departments, Schemes, Projects, Fund Tracker, Expenditure Tracker (+ CSV export), Contractors, Project Progress, Analytics, India Map, Documents & Reports, Data Sources, Data Coverage, Citizen Feedback, About.
  - **Administrative Portal**: `#/admin` & `#/admin/login` (19 modules, 4-role RBAC, immutable audit logs).
  - **JAN NIDHI AI Assistant**: `#/assistant` & global floating chat widget (English & Hindi, SQL + RAG grounded responses).
- **Backend (`backend/`)**: Python 3.12+, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL (`pgvector`), Celery + Redis, HTTPX connectors (`data.gov.in`, `PFMS`, `PAIMANA`, State `IFMS`, `eGramSwaraj`).
- **Transactional Email (Brevo)**: `sib-api-v3-sdk` (with HTTP v3 + SMTP + Resend fallbacks) and JAN NIDHI branded HTML email templates for OTP verification, citizen feedback receipts, and security notifications.
- **Unified Root Entrypoint (`main.py`)**: Serves both the FastAPI API (`/api/v1/*`) and the pure HTML/CSS/JS frontend (`/`) from a single process.

## Local Development (Docker Compose — Recommended)
```bash
cp .env.example .env
docker compose up --build
```
- **Web App (Frontend + Backend)**: `http://localhost:8000`
- **Backend API & Swagger Docs**: `http://localhost:8000/api/v1/docs`
- **Health Check**: `http://localhost:8000/api/v1/health`

## Local Run Without Docker
```bash
pip install -r requirements.txt
python main.py
```

## Deployment on Render
1. Push this repository to GitHub.
2. In Render Dashboard, select **New → Blueprint** and connect the repository (`render.yaml` is included at the root).
3. Render provisions `jannidhi-postgres`, `jannidhi-redis`, `jannidhi-backend`, and `jannidhi-frontend` (static site).
4. Set secrets in Render (`BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, `GROQ_API_KEY` or `OPENAI_API_KEY`, `DATA_GOV_API_KEY`, `ADMIN_BOOTSTRAP_PASSWORD`) and verify `/api/v1/health`.
