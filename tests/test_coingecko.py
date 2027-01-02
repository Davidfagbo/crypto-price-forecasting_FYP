import pytest

from src.ingestion import coingecko

DAY_MS = 24 * 60 * 60 * 1000
JAN_01_MS = 1798761600000           # 2027-01-01 00:00 UTC
JAN_02_MS = JAN_01_MS + DAY_MS      # 2027-01-02 00:00 UTC
NOW_MS = JAN_02_MS + 17 * 60 * 60 * 1000  # 2027-01-02 17:00 UTC

SAMPLE = {
    "prices": [
        [JAN_01_MS, 47000.0],
        [JAN_02_MS, 46900.0],
        [NOW_MS, 46926.01],  # live price CoinGecko appends last
    ],
    "market_caps": [],
    "total_volumes": [],
}


def test_snapshot_is_stored_under_the_day_it_closes():
    rows = coingecko.parse_market_chart(SAMPLE, "BTC", NOW_MS)
    assert [r["date"] for r in rows] == ["2026-12-31", "2027-01-01"]
    assert [r["close"] for r in rows] == [47000.0, 46900.0]


def test_live_price_is_dropped():
    rows = coingecko.parse_market_chart(SAMPLE, "BTC", NOW_MS)
    assert 46926.01 not in [r["close"] for r in rows]


def test_rows_match_the_prices_table():
    row = coingecko.parse_market_chart(SAMPLE, "BTC", NOW_MS)[0]
    assert row["source"] == "coingecko"
    assert row["coin"] == "BTC"
    assert row["open"] is None and row["volume"] is None


def test_snapshot_a_few_seconds_off_midnight_keeps_its_date():
    data = {"prices": [[JAN_02_MS - 5000, 1.0], [JAN_01_MS + 5000, 2.0]]}
    rows = coingecko.parse_market_chart(data, "BTC", NOW_MS)
    assert [(r["date"], r["close"]) for r in rows] == [("2026-12-31", 2.0), ("2027-01-01", 1.0)]


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("COINGECKO_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="COINGECKO_API_KEY"):
        coingecko.get_api_key()


def test_request_sends_key_header_and_params(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return SAMPLE

    def fake_get(url, params, headers, timeout):
        captured.update(url=url, params=params, headers=headers)
        return FakeResponse()

    monkeypatch.setattr(coingecko.requests, "get", fake_get)
    rows = coingecko.fetch_daily_prices("https://example.test/api/v3", "bitcoin", "BTC", 365, "test-key", NOW_MS)

    assert captured["url"] == "https://example.test/api/v3/coins/bitcoin/market_chart"
    assert captured["params"] == {"vs_currency": "usd", "days": 365, "interval": "daily"}
    assert captured["headers"] == {"x-cg-demo-api-key": "test-key"}
    assert len(rows) == 2
