import time
from datetime import datetime, timezone

import requests

KLINES_PATH = "/api/v3/klines"
ONE_DAY_MS = 24 * 60 * 60 * 1000
PAGE_LIMIT = 1000        # Binance's maximum rows per request
PAUSE_SECONDS = 0.2      # wait between requests, to stay well within rate limits


def parse_klines(raw, coin, now_ms):
    rows = []
    for k in raw:
        if k[6] >= now_ms:   # close time not reached yet: today's unfinished candle
            continue
        rows.append({
            "coin": coin,
            "date": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d"),
            "source": "binance",
            "open": float(k[1]),
            "high": float(k[2]),
            "low": float(k[3]),
            "close": float(k[4]),
            "volume": float(k[5]),
        })
    return rows


def fetch_klines(base_url, symbol, interval, start_time=None, end_time=None, limit=PAGE_LIMIT):
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    if start_time is not None:
        params["startTime"] = start_time
    if end_time is not None:
        params["endTime"] = end_time
    response = requests.get(base_url + KLINES_PATH, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def fetch_daily_prices(base_url, symbol, coin, start_ms=0, now_ms=None):
    if now_ms is None:
        now_ms = int(time.time() * 1000)

    all_rows = []
    while True:
        raw = fetch_klines(base_url, symbol, "1d", start_time=start_ms, limit=PAGE_LIMIT)
        if not raw:
            break

        all_rows.extend(parse_klines(raw, coin, now_ms))

        next_start = raw[-1][0] + ONE_DAY_MS
        if len(raw) < PAGE_LIMIT or next_start <= start_ms:
            break

        start_ms = next_start
        time.sleep(PAUSE_SECONDS)

    return all_rows