import src.ingestion.binance as binance

ONE_DAY = binance.ONE_DAY_MS


def make_candles(n):
    """n fake daily candles starting at time 0, in Binance's 12-field format."""
    return [[i * ONE_DAY, "1", "2", "0.5", "1.5", "10", (i + 1) * ONE_DAY - 1,
             "0", 0, "0", "0", "0"] for i in range(n)]


def test_pages_through_full_history(monkeypatch):
    candles = make_candles(2500)
    calls = []

    def fake_fetch_klines(base_url, symbol, interval, start_time=None, end_time=None, limit=1000):
        calls.append(start_time)
        return [c for c in candles if c[0] >= start_time][:limit]

    monkeypatch.setattr(binance, "fetch_klines", fake_fetch_klines)
    monkeypatch.setattr(binance, "PAUSE_SECONDS", 0)

    now_ms = candles[-1][0] + 1          # the last candle is still trading
    rows = binance.fetch_daily_prices("unused", "BTCUSDT", "BTC", start_ms=0, now_ms=now_ms)

    assert len(calls) == 3               # pages of 1000, 1000, 500
    assert len(rows) == 2499             # unfinished last candle dropped
    dates = [r["date"] for r in rows]
    assert len(dates) == len(set(dates)) # no day fetched twice


def test_empty_response_stops(monkeypatch):
    monkeypatch.setattr(binance, "fetch_klines", lambda *a, **k: [])
    assert binance.fetch_daily_prices("unused", "BTCUSDT", "BTC", now_ms=0) == []