from src.ingestion.binance import parse_klines

# Two real daily candles from Binance (BTCUSDT), fetched on 30 Dec 2026.
# Row 1 = 29 Dec (finished). Row 2 = 30 Dec (still trading when fetched).
SAMPLE_KLINES = [
    [1798502400000, "49024.36000000", "49299.99000000", "47735.60000000",
     "48074.98000000", "18623.52194000", 1798588799999, "903088451.14345560",
     3000106, "9005.91435000", "436936117.95337940", "0"],
    [1798588800000, "48074.97000000", "49249.99000000", "47703.30000000",
     "48317.99000000", "15758.54630000", 1798675199999, "765209914.45923110",
     2940284, "7869.38591000", "382166033.51886720", "0"],
]

# A fixed "current time" during 30 Dec 2026 (UTC), so the result never depends on today's date.
NOW_MS = 1798600000000


def test_unfinished_candle_is_dropped():
    rows = parse_klines(SAMPLE_KLINES, coin="BTC", now_ms=NOW_MS)
    assert len(rows) == 1


def test_row_is_parsed_correctly():
    row = parse_klines(SAMPLE_KLINES, coin="BTC", now_ms=NOW_MS)[0]
    assert row["date"] == "2026-12-29"
    assert row["close"] == 48074.98
    assert isinstance(row["close"], float)
    assert row["source"] == "binance"