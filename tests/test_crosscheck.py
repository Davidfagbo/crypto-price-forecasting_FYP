import pytest

from src.db import create_tables, get_connection, upsert_prices
from src.ingestion.crosscheck import compare_sources

TOLERANCE = 0.02


def row(date, source, close):
    return {"coin": "BTC", "date": date, "source": source,
            "open": None, "high": None, "low": None, "close": close, "volume": None}


@pytest.fixture
def conn(tmp_path):
    conn = get_connection(tmp_path / "test.db")
    create_tables(conn)
    upsert_prices(conn, [
        row("2026-12-29", "binance", 100.0), row("2026-12-29", "coingecko", 101.0),  # 1% off
        row("2026-12-30", "binance", 100.0), row("2026-12-30", "coingecko", 95.0),   # 5% off
        row("2026-12-31", "binance", 100.0),                                          # Binance only
        row("2027-01-01", "coingecko", 100.0),                                        # CoinGecko only
    ])
    yield conn
    conn.close()


def test_only_dates_in_both_sources_are_compared(conn):
    assert compare_sources(conn, "BTC", TOLERANCE)["days_compared"] == 2


def test_differences_over_tolerance_are_flagged(conn):
    result = compare_sources(conn, "BTC", TOLERANCE)
    assert [d for d, _ in result["flagged"]] == ["2026-12-30"]
    assert result["max_diff"] == pytest.approx(0.05)
    assert result["max_diff_date"] == "2026-12-30"
    assert result["median_diff"] == pytest.approx(0.03)


def test_coingecko_days_missing_from_binance_are_counted(conn):
    assert compare_sources(conn, "BTC", TOLERANCE)["missing_in_reference"] == 1


def test_coin_with_no_data(conn):
    result = compare_sources(conn, "ETH", TOLERANCE)
    assert result["days_compared"] == 0 and result["max_diff"] is None
