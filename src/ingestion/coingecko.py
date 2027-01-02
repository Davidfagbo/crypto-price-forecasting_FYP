"""Daily USD closing prices from CoinGecko, used to cross-check the Binance data."""
import os
from datetime import datetime, timezone

import requests

SOURCE = "coingecko"
API_KEY_ENV = "COINGECKO_API_KEY"
API_KEY_HEADER = "x-cg-demo-api-key"
MARKET_CHART_PATH = "/coins/{coin_id}/market_chart"
ONE_DAY_MS = 24 * 60 * 60 * 1000
SNAPSHOT_WINDOW_MS = 60 * 60 * 1000  # a daily point must sit within 1 hour of 00:00 UTC


def get_api_key():
    key = os.environ.get(API_KEY_ENV)
    if not key:
        raise RuntimeError(f"{API_KEY_ENV} is not set. Add it to .env in the project root.")
    return key


def fetch_market_chart(base_url, coin_id, days, api_key, vs_currency="usd"):
    response = requests.get(
        base_url + MARKET_CHART_PATH.format(coin_id=coin_id),
        params={"vs_currency": vs_currency, "days": days, "interval": "daily"},
        headers={API_KEY_HEADER: api_key},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def parse_market_chart(data, coin, now_ms):
    """Turn CoinGecko's [timestamp_ms, price] pairs into rows shaped like the Binance rows.

    CoinGecko's daily point at 00:00 UTC on day D is the price at the moment day D-1
    ends, so it is stored under D-1, the date of the Binance candle it should match.
    """
    today_midnight_ms = now_ms - now_ms % ONE_DAY_MS
    rows = {}
    for ts, price in data.get("prices", []):
        snapshot_ms = round(ts / ONE_DAY_MS) * ONE_DAY_MS
        if abs(ts - snapshot_ms) > SNAPSHOT_WINDOW_MS:
            continue  # not a daily snapshot, e.g. the live price CoinGecko appends last
        if snapshot_ms > today_midnight_ms:
            continue
        close_day_ms = snapshot_ms - ONE_DAY_MS
        date = datetime.fromtimestamp(close_day_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
        rows[date] = {
            "coin": coin,
            "date": date,
            "source": SOURCE,
            "open": None,
            "high": None,
            "low": None,
            "close": float(price),
            "volume": None,  # CoinGecko volume is USD across all exchanges, not comparable
        }
    return [rows[d] for d in sorted(rows)]


def fetch_daily_prices(base_url, coin_id, coin, days, api_key, now_ms=None):
    if now_ms is None:
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    data = fetch_market_chart(base_url, coin_id, days, api_key)
    return parse_market_chart(data, coin, now_ms)
