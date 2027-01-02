"""Checks on the real database. Skipped when it is absent, e.g. in CI."""
from contextlib import closing

import pytest

from src.config import PROJECT_ROOT, load_config
from src.db import get_connection
from src.ingestion.validate import validate_coin

CONFIG = load_config()
DB_PATH = PROJECT_ROOT / CONFIG["db_path"]

pytestmark = pytest.mark.skipif(not DB_PATH.exists(), reason="no local price database")


@pytest.fixture(scope="module")
def conn():
    with closing(get_connection(DB_PATH)) as conn:
        yield conn


@pytest.mark.parametrize("ticker", [c["ticker"] for c in CONFIG["coins"]])
def test_price_history_is_clean(conn, ticker):
    result = validate_coin(conn, ticker, CONFIG)
    assert conn.execute(
        "SELECT COUNT(*) FROM prices WHERE coin = ? AND source = 'binance'", (ticker,)
    ).fetchone()[0] > 0, f"no Binance data for {ticker}"
    assert result["date_gaps"] == []
    assert result["open_gaps"] == []
    assert result["ohlc_violations"] == []
