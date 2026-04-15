# Copyright (c) 2026 Gaurav Santhalia

from datetime import datetime, timezone
import urllib.parse
import urllib.request
import json


def get_realtime_selected_to_usd(currency_code: str) -> tuple[float, str]:
    if currency_code == "USD":
        return 1.0, datetime.now(timezone.utc).isoformat()

    # Free exchange rate provider; no API key required.
    base = urllib.parse.quote(currency_code)
    url = f"https://open.er-api.com/v6/latest/{base}"

    with urllib.request.urlopen(url, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))

    rates = payload.get("rates", {})
    usd_rate = rates.get("USD")
    if usd_rate is None:
        raise ValueError("USD conversion rate unavailable")

    update_time = payload.get("time_last_update_utc")
    if update_time:
        timestamp = update_time
    else:
        timestamp = datetime.now(timezone.utc).isoformat()

    return float(usd_rate), timestamp
