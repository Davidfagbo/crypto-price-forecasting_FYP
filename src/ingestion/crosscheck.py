"""Fetch CoinGecko prices and compare each day's close with Binance's."""
import statistics
import time
from contextlib import closing

from src.config import PROJECT_ROOT, load_config, load_env
from src.db import create_tables, get_connection, upsert_prices
from src.ingestion import coingecko

REFERENCE_SOURCE = "binance"
PAUSE_SECONDS = 2
MAX_FLAGGED_SHOWN = 5


def compare_sources(conn, coin, tolerance, reference=REFERENCE_SOURCE, other=coingecko.SOURCE):
    """Relative close difference |other - reference| / reference on every date both sources have."""
    pairs = conn.execute(
        """
        SELECT r.date, r.close, o.close
        FROM prices r
        JOIN prices o ON o.coin = r.coin AND o.date = r.date
        WHERE r.coin = ? AND r.source = ? AND o.source = ?
        ORDER BY r.date
        """,
        (coin, reference, other),
    ).fetchall()
    missing = conn.execute(
        """
        SELECT COUNT(*) FROM prices o
        WHERE o.coin = ? AND o.source = ?
          AND NOT EXISTS (SELECT 1 FROM prices r
                          WHERE r.coin = o.coin AND r.date = o.date AND r.source = ?)
        """,
        (coin, other, reference),
    ).fetchone()[0]

    diffs = [(date, abs(o_close - r_close) / r_close) for date, r_close, o_close in pairs]
    result = {
        "coin": coin,
        "days_compared": len(diffs),
        "missing_in_reference": missing,
        "median_diff": None,
        "max_diff": None,
        "max_diff_date": None,
        "flagged": [(date, diff) for date, diff in diffs if diff > tolerance],
    }
    if diffs:
        result["median_diff"] = statistics.median(diff for _, diff in diffs)
        result["max_diff_date"], result["max_diff"] = max(diffs, key=lambda d: d[1])
    return result


def format_result(result, tolerance):
    coin = result["coin"]
    if not result["days_compared"]:
        return f"{coin}: no overlapping days to compare"
    line = (
        f"{coin}: {result['days_compared']} days, median {result['median_diff']:.3%}, "
        f"max {result['max_diff']:.3%} ({result['max_diff_date']}), "
        f"{len(result['flagged'])} over {tolerance:.1%}"
    )
    if result["missing_in_reference"]:
        line += f", {result['missing_in_reference']} CoinGecko day(s) missing from Binance"
    for date, diff in result["flagged"][:MAX_FLAGGED_SHOWN]:
        line += f"\n    {date}: {diff:.3%}"
    return line


def crosscheck(config):
    load_env()
    api_key = coingecko.get_api_key()
    tolerance = config["crosscheck_tolerance"]
    results = []
    with closing(get_connection(PROJECT_ROOT / config["db_path"])) as conn:
        create_tables(conn)
        for i, coin in enumerate(config["coins"]):
            if i:
                time.sleep(PAUSE_SECONDS)
            rows = coingecko.fetch_daily_prices(
                config["coingecko_base_url"],
                coin["coingecko_id"],
                coin["ticker"],
                config["coingecko_days"],
                api_key,
            )
            upsert_prices(conn, rows)
            result = compare_sources(conn, coin["ticker"], tolerance)
            print(format_result(result, tolerance))
            results.append(result)
    return results


def main():
    crosscheck(load_config())


if __name__ == "__main__":
    main()
