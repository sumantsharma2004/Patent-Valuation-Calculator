# System Architecture and Data Flow (Dynamic Version)

## Backend Modules

- `app/main.py`: API routes and workflow orchestration
- `app/schemas.py`: request/response contracts
- `app/currency_service.py`: real-time exchange-rate lookup
- `app/formula_engine.py`: formula computation and recalibration
- `app/pdf_service.py`: structured PDF generation (`reportlab`)

## Formula Engine Structure

- Inputs are domain-named fields (no Excel cell IDs in API/UI)
- Monetary values are accepted in selected currency-million
- Runtime FX conversion flow:
  1. Selected currency -> USD conversion rate fetched from API
  2. Calculations performed in USD-million
  3. Monetary outputs converted back to selected currency-million
- Output returns:
  - tabular rows
  - selected currency
  - FX rate used
  - FX timestamp used

## Updated Formula Set

- `Total Global Sales (Million) = Base Year Sales (Million) * (1 + CAGR) ^ YearOffset`
- `Potential Product Sales (Million) = Total Global Sales (Million) * Market Share (decimal)`
- `Royalty Earnings (Million) = Potential Product Sales (Million) * Royalty Rate (decimal)`
- `Discount Rate Factor = 1 / ((1 + Risk Adjusted Discount Rate) ^ YearIndex)`
- `Present IP Value = Royalty Earnings * Discount Rate Factor`

## API Flow

1. Frontend sends `POST /api/generate` with form values and selected currency.
2. Backend fetches real-time FX and computes full table.
3. Frontend renders updated table from response.
4. User edits fields and regenerates.
5. PDF action calls `POST /generate-pdf`.
6. Backend regenerates values and returns a downloadable PDF.

## Frontend Interaction Model

- Currency dropdown: `USD` / `EUR`
- Generate/Regenerate: updates table without reload
- Download PDF: fetches a formatted PDF report without persistence
- Labels remain business-friendly (no B3/B5/B6/B8 references)

## Production Hardening Suggestions

- Add short-lived FX cache with timestamp and failover provider
- Add formula-version table and migration strategy
- Add regression tests against locked Excel baseline cases
- Add role-based auth and run-level audit trail
- Add async job queue for heavy report generation
