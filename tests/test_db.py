from src.db import get_connection, create_tables, upsert_prices, get_latest_date


def make_row(date="2026-01-01", close=100.0):
    return {"coin": "BTC", "date": date, "source": "binance",
            "open": 99.0, "high": 101.0, "low": 98.0, "close": close, "volume": 10.0}


def setup_db(tmp_path):
    conn = get_connection(tmp_path / "test.db")
    create_tables(conn)
    return conn


def count_rows(conn):
    return conn.execute("SELECT COUNT(*) FROM prices").fetchone()[0]


def test_latest_date_empty(tmp_path):
    conn = setup_db(tmp_path)
    assert get_latest_date(conn, "BTC", "binance") is None


def test_same_row_twice_gives_one_row(tmp_path):
    conn = setup_db(tmp_path)
    upsert_prices(conn, [make_row()])
    upsert_prices(conn, [make_row()])
    assert count_rows(conn) == 1


def test_reinsert_updates_value(tmp_path):
    conn = setup_db(tmp_path)
    upsert_prices(conn, [make_row(close=100.0)])
    upsert_prices(conn, [make_row(close=105.0)])
    stored = conn.execute("SELECT close FROM prices").fetchone()[0]
    assert stored == 105.0


def test_latest_date_with_rows_out_of_order(tmp_path):
    conn = setup_db(tmp_path)
    upsert_prices(conn, [make_row("2026-01-01"), make_row("2026-01-03"), make_row("2026-01-02")])
    assert get_latest_date(conn, "BTC", "binance") == "2026-01-03"
    assert get_latest_date(conn, "ETH", "binance") is None