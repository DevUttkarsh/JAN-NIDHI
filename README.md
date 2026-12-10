# JAN NIDHI
**Every Rupee Accounted For. Every Project Visible.**

JAN NIDHI is an independent, API-first, data-driven, AI-enabled **National Government Fund Tracking & Accountability Platform** for India.

## Core Principles
- **Read-Only Public Transparency**: JAN NIDHI collects, normalizes, and presents official public data. It never allocates, sanctions, releases, transfers, or modifies government records.
- **Separated Financial Categories**: Budget Allocations, Financial Sanctions, Fund Releases, Recorded Expenditure, Adjustments, and Unspent Released Balances are tracked separately and never arbitrarily merged.
- **Physical vs. Financial Separation**: Official physical progress is tracked independently from financial utilization.
- **Honest Geographical Coverage**: Supports India → State/UT (all 28 States + 8 UTs) → District → Block/City → Municipality/Panchayat → Department → Scheme → Project, clearly marking unintegrated jurisdictions as `Not integrated`.

## Architecture
- **Frontend (`frontend/`)**: Pure **HTML5, CSS3, and Vanilla ES6+ JavaScript** (no React/Next.js build step), Chart.js, Leaflet, and inline SVG iconography (zero raster images/logos), with **Dark+Blue (default) / Light+Blue / System** themes, collapsible sidebar workspace, skeleton loaders, toast notifications, and responsive layouts.
  - **Public Citizen Portal**: Home, National Dashboard, States & UTs, Departments, Schemes, Projects, Fund Tracker, Expenditure Tracker (+ CSV export), Contractors, Project Progress, Analytics, India Map, Documents & Reports, Data Sources, Data Coverage, Citizen Feedback, About.
  - **Centralized Role-Based Authentication (`#/login`, `#/signup`)**: Single unified login for Citizens, Reviewers, and Administrators with automatic role-based routing, Password (with Remember Me & SVG show/hide toggle), Email-only OTP (`Get OTP` + 60-second resend timer), Email OTP Password Reset (`Forgot password?`), and `#/privacy` / `#/terms`.
  - **Administrative Portal (`#/admin`)**: Role-scoped access across `data_reviewer`, `data_administrator`, and `super_administrator` with immutable audit logs.
  - **JAN NIDHI AI Assistant (`#/assistant` & Floating Copilot)**: Bilingual English & Hindi assistant powered by **Groq (`qwen/qwen3.8-27b`)** primary (with NVIDIA NIM secondary and DB-grounded fallback), role-aware software guidance, and persistent rate limiting (3 guest messages/IP; 7 messages/minute sliding window for signed-in users).
- **Backend (`backend/`)**: Python 3.12+, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL (`pgvector`), Celery + Redis, HTTPX connectors (`data.gov.in`, `PFMS`, `PAIMANA`, State `IFMS`, `eGramSwaraj`).
- **Transactional Email (Brevo)**: `sib-api-v3-sdk` (with HTTP v3 + SMTP + Resend fallbacks) and JAN NIDHI branded HTML email templates for OTP verification, password resets, and citizen feedback receipts.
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
# 1. Create and activate a virtual environment
python -m venv backend/.venv
# Windows PowerShell:
.\backend\.venv\Scripts\Activate.ps1
# Linux/macOS:
# source backend/.venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables (optional — defaults to local SQLite ./jannidhi_dev.db)
cp .env.example .env
# For local SQLite without PostgreSQL, set:
# DATABASE_URL=sqlite:///./jannidhi_dev.db

# 4. Start the unified FastAPI + Frontend server
python main.py
```
- **Web App:** `http://localhost:8000`
- **API Docs (Swagger):** `http://localhost:8000/api/v1/docs`
- **Health Check:** `http://localhost:8000/api/v1/health`

## Brevo Email OTP Setup
1. Create an API key in **Brevo Dashboard → SMTP & API → API Keys**.
2. Add and verify your sender email in **Brevo Dashboard → Senders, Domains & Dedicated IPs → Senders**.
3. Set in `.env` (or Render Environment Variables):
   ```env
   BREVO_API_KEY=your_brevo_v3_api_key
   BREVO_SENDER_NAME=JAN NIDHI
   BREVO_SENDER_EMAIL=your_verified_sender@example.com
   OTP_ALLOW_PREVIEW_FALLBACK=false
   ```
4. **Important for Cloud Hosting (Render):** If **Authorized IPs** (`https://app.brevo.com/security/authorised_ips`) is enabled in Brevo, cloud servers with dynamic IPs will receive `401 Unauthorized`. Disable/deactivate Authorized IPs in Brevo before deploying to Render.

## Evidence & Document Dossier
- `GET /api/v1/documents` — List archived official documents, utilization certificates, and sanction orders.
- `GET /api/v1/documents/{document_id}` — Fetch full evidence metadata and `extracted_text` for the in-app **Official Evidence Dossier** modal.
- `GET /api/v1/documents/{document_id}/view` — Printable HTML **Official Evidence Dossier** view.

## Verification & Quality Checks
```bash
python -m ruff check backend/app backend/tests
python -m pytest backend/tests
```

## Deployment on Render
1. Push this repository to GitHub (`.env` and local `.db` files are gitignored).
2. In Render Dashboard, select **New → Blueprint** and connect the repository (`render.yaml` is included at the root).
3. Render provisions `jannidhi-postgres`, `jannidhi-redis`, `jannidhi-backend`, and `jannidhi-frontend`.
4. In `jannidhi-backend` → **Environment**, set secrets (`BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, `BREVO_SENDER_NAME`, and optionally `GROQ_API_KEY`, `NVIDIA_API_KEY`, `DATA_GOV_API_KEY`, `ADMIN_BOOTSTRAP_PASSWORD`).
5. Verify `https://<your-backend-url>/api/v1/health` returns `200 OK`. *(Note: Render Free Tier instances spin down after 15 minutes of inactivity, so the first request after sleep may take ~30–50 seconds.)*
