# Copyright (c) 2026 Gaurav Santhalia

from datetime import datetime
from pathlib import Path
import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from .currency_service import get_realtime_selected_to_usd
from .formula_engine import FORMULA_VERSION, calculate_table
from .pdf_service import build_pdf_bytes
from .schemas import GenerateRequest, GenerateResponse

app = FastAPI(title="Patent Valuation Calculator API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _calculate_from_request(request: GenerateRequest) -> tuple[dict, dict]:
    input_dict = request.input_payload.model_dump()
    # Accept either decimal or percent-style inputs:
    # 0.05 -> 5%, 5 -> 5%, 1 -> 1%.
    if input_dict["market_share_decimal"] >= 1:
        input_dict["market_share_decimal"] = input_dict["market_share_decimal"] / 100
    if input_dict["royalty_rate_decimal"] >= 1:
        input_dict["royalty_rate_decimal"] = input_dict["royalty_rate_decimal"] / 100

    try:
        fx_selected_to_usd, fx_timestamp = get_realtime_selected_to_usd(input_dict["currency_code"])
    except Exception:
        raise HTTPException(status_code=502, detail="Failed to fetch real-time exchange rate")
    table = calculate_table(input_dict, fx_selected_to_usd, fx_timestamp)
    return input_dict, table


def _safe_filename(company_name: str) -> str:
    trimmed = company_name.strip()
    cleaned = re.sub(r"[^A-Za-z0-9 _-]", "", trimmed).strip()
    normalized = re.sub(r"\s+", "_", cleaned)
    return normalized or "patent_valuation"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
@app.post("/api/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest):
    input_dict, table = _calculate_from_request(request)
    return {
        "input_payload": input_dict,
        "generated_table": table,
    }


@app.post("/generate-pdf")
@app.post("/api/generate-pdf")
def generate_pdf(request: GenerateRequest):
    input_dict, table = _calculate_from_request(request)
    pdf_bytes = build_pdf_bytes(input_payload=input_dict, generated_table=table, formula_version=FORMULA_VERSION)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{_safe_filename(input_dict['company_name'])}_patent_valuation_{stamp}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


static_dir = Path(__file__).resolve().parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
