# Copyright (c) 2026 Gaurav Santhalia

from typing import Literal
from pydantic import BaseModel, Field, field_validator

CurrencyCode = Literal["USD", "EUR"]


class InputPayload(BaseModel):
    company_name: str = Field(min_length=1, max_length=120)
    start_year: int = Field(ge=1900, le=3000)
    year_range: int = Field(ge=1, le=30)

    currency_code: CurrencyCode = "USD"

    # Monetary inputs are now in million units of selected currency.
    global_sales_start_musd: float = Field(ge=0)
    market_share_decimal: float = Field(ge=0)

    cagr_pct: float = Field(ge=0, le=500)
    royalty_rate_decimal: float = Field(ge=0)
    risk_adjusted_discount_rate_pct: float = Field(ge=0, le=100)

    @field_validator("company_name")
    @classmethod
    def validate_company_name(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("company_name is required")
        if len(trimmed) > 120:
            raise ValueError("company_name must be at most 120 characters")
        return trimmed


class GenerateRequest(BaseModel):
    input_payload: InputPayload


class TableRow(BaseModel):
    metric: str
    format: str
    values: list[float | int]


class GeneratedTable(BaseModel):
    years: list[int]
    rows: list[TableRow]
    currency_code: CurrencyCode
    fx_selected_to_usd: float
    fx_timestamp_utc: str


class GenerateResponse(BaseModel):
    input_payload: InputPayload
    generated_table: GeneratedTable
