Copyright (c) 2026 Gaurav Santhalia

# Patent Valuation Calculator

A web application for forward patent valuation with real-time currency conversion and PDF export.

## What This Project Does

1. Takes business inputs from a form.
2. Computes a multi-year valuation table using deterministic formulas.
3. Fetches live FX rate for selected currency normalization.
4. Exports the generated valuation table as a PDF report.

Current scope: stateless service, no database.

## Tech Stack

- Frontend: React + TypeScript + Vite
- Backend: FastAPI + Pydantic
- PDF generation: ReportLab
- Financial precision: Python `Decimal`
- Container runtime: Docker + Docker Compose
- Web serving/proxy: Nginx (frontend container)

## Repository Layout

- `frontend/`: React UI
- `backend/app/main.py`: API routes and orchestration
- `backend/app/schemas.py`: request/response models and validation
- `backend/app/formula_engine.py`: valuation computation logic
- `backend/app/currency_service.py`: real-time FX fetch
- `backend/app/pdf_service.py`: PDF builder
- `deploy/nginx/frontend.conf`: Nginx SPA and API proxy config
- `docker-compose.yml`: local production-like multi-container setup
- `docs/architecture.md`: architecture and data-flow notes

## Prerequisites

- Docker Desktop
- Git

For non-Docker development:

- Python 3.12
- Node.js 20+
- npm

## Quick Start (Recommended)

This project is configured to serve on `http://localhost:8001`.

1. Build and start all services:

```bash
docker compose up --build
```

2. Open:

```text
http://localhost:8001
```

3. Stop services:

```bash
docker compose down
```

## Runtime Topology (Docker)

- Frontend container:
  - Builds static assets with Vite
  - Serves via Nginx on container port `80`
  - Published as host `8001`
- Backend container:
  - Runs FastAPI (`uvicorn`) on container port `8000`
  - Exposed to Compose network (not published to host by default)
- Nginx routing:
  - `/api/*` -> `http://backend:8000/api/*`
  - `/health` -> `http://backend:8000/health`
  - `/` -> SPA fallback (`index.html`)

## Free Deployment (Render)

This repo includes a root `Dockerfile` and `render.yaml` for a single-service Render deployment. The Docker image builds the React frontend, copies the static output into FastAPI, and serves the UI plus API from the same origin.

1. Push this repo to GitHub.
2. In Render, create a new Blueprint from this repository.
3. Use the `free` plan service defined in `render.yaml`.
4. After deploy, open the generated `.onrender.com` URL.

## Local Development (Without Docker)

Use this only if you intentionally want split frontend/backend processes.

### Start backend

```bash
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

### Start frontend

```bash
cd frontend
npm.cmd install
npm.cmd run dev
```

Frontend URL:

```text
http://127.0.0.1:5173
```

Important: frontend currently calls `"/api/..."` on the same origin.  
If running split-mode locally, configure Vite proxy or set an explicit API base URL in `frontend/src/App.tsx`.

## API Endpoints

- `GET /health`
- `POST /api/generate`
- `POST /api/generate-pdf`

Legacy route aliases (also supported):

- `POST /generate`
- `POST /generate-pdf`

## Generate API Contract

### Request body (`POST /api/generate`)

```json
{
  "input_payload": {
    "company_name": "Sample",
    "start_year": 2026,
    "year_range": 5,
    "currency_code": "USD",
    "global_sales_start_musd": 17300,
    "market_share_decimal": 1,
    "cagr_pct": 9.4,
    "royalty_rate_decimal": 5,
    "risk_adjusted_discount_rate_pct": 15
  }
}
```

### Input interpretation notes

- `market_share_decimal` and `royalty_rate_decimal` accept both styles:
  - decimal style: `0.05` means 5%
  - percent style: `5` means 5%
  - input `1` is interpreted as 1% (not 100%)
- `currency_code` currently supports: `USD`, `EUR`

## Formula Reference

- `Total Global Sales = Base Sales * (1 + CAGR) ^ YearOffset`
- `Potential Product Sales = Total Global Sales * Market Share`
- `Royalty Earnings = Potential Product Sales * Royalty Rate`
- `Discount Rate Factor = 1 / ((1 + Risk Adjusted Discount Rate) ^ YearIndex)`
- `Present IP Value = Royalty Earnings * Discount Rate Factor`

Calculation flow:

1. Convert selected currency inputs to USD using live FX.
2. Compute in USD for consistency.
3. Convert monetary outputs back to selected currency for response/UI.

## Validation Rules

Defined in `backend/app/schemas.py`:

- `company_name`: required, max 120 chars
- `start_year`: 1900 to 3000
- `year_range`: 1 to 30
- `global_sales_start_musd`: `>= 0`
- `market_share_decimal`: `>= 0`
- `cagr_pct`: 0 to 500
- `royalty_rate_decimal`: `>= 0`
- `risk_adjusted_discount_rate_pct`: 0 to 100

## Operational Notes

- No persistence layer exists; every request computes fresh output.
- Backend depends on outbound internet for live FX (`open.er-api.com`).
- If FX lookup fails, backend returns HTTP `502`.

## Troubleshooting

### "Failed to generate" in UI

Most common causes:

1. Running frontend and backend in different modes (Docker vs local split mode).
2. Opening `localhost:5173` while expecting Docker Nginx proxy behavior.
3. Backend container not healthy.
4. Invalid input rejected by backend validation.

Useful diagnostics:

```bash
docker compose ps
docker compose logs backend
docker compose logs frontend
```

For Docker mode, always use:

```text
http://localhost:8001
```

### Port conflict on 8001

Change `docker-compose.yml` frontend port mapping:

```yaml
ports:
  - "YOUR_PORT:80"
```

Then restart:

```bash
docker compose down
docker compose up --build
```

## Production Readiness Checklist

Before enterprise deployment, add:

1. Environment-based configuration and secret management.
2. Authentication and authorization.
3. Structured logging and centralized observability.
4. Formula regression test suite with baseline fixtures.
5. FX response caching + backup provider.
6. CI/CD pipeline with security scanning.
7. Container image versioning and release process.

## Common Commands

```bash
# Start/rebuild containers
docker compose up --build

# Stop containers
docker compose down

# Follow backend logs
docker compose logs -f backend

# Follow frontend logs
docker compose logs -f frontend
```
