# Copyright (c) 2026 Gaurav Santhalia

from decimal import Decimal, ROUND_HALF_UP, getcontext

FORMULA_VERSION = "v3.0.0"

# Keep high precision internally, then round at display layer.
getcontext().prec = 28


def _d(value: float | int) -> Decimal:
    return Decimal(str(value))


def _round(value: Decimal, places: int) -> float:
    q = Decimal("1") if places == 0 else Decimal("1." + ("0" * places))
    return float(value.quantize(q, rounding=ROUND_HALF_UP))


def calculate_table(input_payload: dict, fx_selected_to_usd: float, fx_timestamp_utc: str) -> dict:
    start_year = int(input_payload["start_year"])
    year_range = int(input_payload["year_range"])
    currency_code = input_payload["currency_code"]

    global_sales_start_selected_m = _d(input_payload["global_sales_start_musd"])
    market_share_decimal = _d(input_payload["market_share_decimal"])

    cagr_pct = _d(input_payload["cagr_pct"])
    royalty_rate_decimal = _d(input_payload["royalty_rate_decimal"])
    risk_adjusted_discount_rate_pct = _d(input_payload["risk_adjusted_discount_rate_pct"])

    selected_to_usd = _d(fx_selected_to_usd)
    usd_to_selected = Decimal("1") / selected_to_usd

    # Compute in USD-million internally for consistent financial logic.
    global_sales_start_usd_m = global_sales_start_selected_m * selected_to_usd

    growth = Decimal("1") + (cagr_pct / Decimal("100"))
    discount_rate = risk_adjusted_discount_rate_pct / Decimal("100")

    years: list[int] = []
    year_index: list[int] = []

    global_sales_selected_values: list[Decimal] = []
    market_share_values_decimal: list[Decimal] = []
    product_sales_selected_values: list[Decimal] = []
    royalty_values_pct: list[Decimal] = []
    royalty_earnings_selected_values: list[Decimal] = []
    discount_rate_values_pct: list[Decimal] = []
    discount_factor_values: list[Decimal] = []
    present_ip_selected_values: list[Decimal] = []

    for i in range(1, year_range + 1):
        years.append(start_year + i - 1)
        year_index.append(i)

        # Projected totals in USD-million.
        total_global_sales_usd_m = global_sales_start_usd_m * (growth ** Decimal(i - 1))
        potential_product_sales_usd_m = total_global_sales_usd_m * market_share_decimal

        # Royalty Earnings = B6 * B5
        royalty_earnings_usd_m = royalty_rate_decimal * potential_product_sales_usd_m

        # Discount Rate Factor = 1 / ((1 + B8) ^ B2)
        discount_rate_factor = Decimal("1") / ((Decimal("1") + discount_rate) ** Decimal(i))

        # Present IP Value = B7 * B9
        present_ip_usd_m = royalty_earnings_usd_m * discount_rate_factor

        # Convert monetary outputs back to selected currency-million for UI.
        global_sales_selected_values.append(total_global_sales_usd_m * usd_to_selected)
        product_sales_selected_values.append(potential_product_sales_usd_m * usd_to_selected)
        royalty_earnings_selected_values.append(royalty_earnings_usd_m * usd_to_selected)
        present_ip_selected_values.append(present_ip_usd_m * usd_to_selected)

        market_share_values_decimal.append(market_share_decimal)
        royalty_values_pct.append(royalty_rate_decimal * Decimal("100"))
        discount_rate_values_pct.append(discount_rate * Decimal("100"))
        discount_factor_values.append(discount_rate_factor)

    rows = [
        {"metric": "YEAR", "format": "int", "values": year_index},
        {"metric": "Total Global Sales (Million)", "format": "money_2", "values": [_round(v, 2) for v in global_sales_selected_values]},
        {"metric": "Market Share", "format": "percent_2", "values": [_round(v * Decimal("100"), 2) for v in market_share_values_decimal]},
        {"metric": "Potential Product Sales (Million)", "format": "money_2", "values": [_round(v, 2) for v in product_sales_selected_values]},
        {"metric": "Royalty", "format": "percent_2", "values": [_round(v, 2) for v in royalty_values_pct]},
        {"metric": "Royalty Earnings (Million)", "format": "money_2", "values": [_round(v, 2) for v in royalty_earnings_selected_values]},
        {"metric": "Risk Adjusted Discount Rate", "format": "percent_2", "values": [_round(v, 2) for v in discount_rate_values_pct]},
        {"metric": "Discount Rate Factor", "format": "number_4", "values": [_round(v, 4) for v in discount_factor_values]},
        {"metric": "Present IP Value (Million)", "format": "money_2", "values": [_round(v, 2) for v in present_ip_selected_values]},
    ]

    return {
        "years": years,
        "rows": rows,
        "currency_code": currency_code,
        "fx_selected_to_usd": _round(selected_to_usd, 8),
        "fx_timestamp_utc": fx_timestamp_utc,
    }
