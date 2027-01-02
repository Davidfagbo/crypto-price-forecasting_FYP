import pytest

from src.db import create_tables, get_connection, upsert_prices
from src.ingestion.validate import find_date_gaps, find_ohlc_violations, find_open_gaps

TOLERANCE = 0.02


def candle(date, open_, close, high=None, low=None, volume=10.0, coin="BTC", source="binance"):
    return {"coin": coin, "date": date, "source": source, "open": open_,
            "high": high if high is not None else max(open_, close),
            "low": low if low is not None else min(open_, close),
            "close": close, "volume": volume}


@pytest.fixture
def conn(tmp_path):
    conn = get_connection(tmp_path / "test.db")
    create_tables(conn)
    yield conn
    conn.close()


def test_consecutive_days_have_no_gaps(conn):
    upsert_prices(conn, [candle("2026-12-30", 100, 101), candle("2026-12-31", 101, 102),
                         candle("2027-01-01", 102, 103)])
    assert find_date_gaps(conn, "BTC") == []


def test_missing_day_is_found(conn):
    upsert_prices(conn, [candle("2026-12-29", 100, 101), candle("2026-12-31", 101, 102)])
    assert find_date_gaps(conn, "BTC") == [("2026-12-29", "2026-12-31")]


def test_gaps_are_checked_per_coin_and_source(conn):
    upsert_prices(conn, [candle("2026-12-29", 100, 101), candle("2026-12-30", 101, 102),
                         candle("2026-12-31", 5, 5, coin="ETH"),
                         candle("2026-12-31", 5, 5, source="coingecko")])
    assert find_date_gaps(conn, "BTC") == []


def test_small_open_gap_is_accepted(conn):
    upsert_prices(conn, [candle("2026-12-30", 100, 100), candle("2026-12-31", 100.5, 101)])
    assert find_open_gaps(conn, "BTC", TOLERANCE) == []


def test_large_open_gap_is_flagged(conn):
    upsert_prices(conn, [candle("2026-12-30", 100, 100), candle("2026-12-31", 105, 106)])
    [(date, prev_close, open_, gap)] = find_open_gaps(conn, "BTC", TOLERANCE)
    assert (date, prev_close, open_) == ("2026-12-31", 100, 105)
    assert gap == pytest.approx(0.05)


def test_known_open_gap_is_not_flagged(conn):
    upsert_prices(conn, [candle("2026-12-30", 100, 100), candle("2026-12-31", 105, 106)])
    assert find_open_gaps(conn, "BTC", TOLERANCE, known=["2026-12-31"]) == []


def test_valid_candle_passes(conn):
    upsert_prices(conn, [candle("2026-12-31", 100, 101, high=103, low=99)])
    assert find_ohlc_violations(conn, "BTC") == []


@pytest.mark.parametrize("bad", [
    {"high": 100.5},      # high below the close
    {"low": 100.5},       # low above the open
    {"low": 0},           # zero price
    {"volume": -1.0},     # negative volume
    {"volume": None},     # missing value
])
def test_impossible_candle_is_flagged(conn, bad):
    row = candle("2026-12-31", 100, 101, high=103, low=99)
    row.update(bad)
    upsert_prices(conn, [row])
    assert find_ohlc_violations(conn, "BTC") == ["2026-12-31"]
