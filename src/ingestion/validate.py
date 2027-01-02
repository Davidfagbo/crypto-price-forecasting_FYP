"""Data-quality checks on the stored price history."""
import sys
from contextlib import closing

from src.config import PROJECT_ROOT, load_config
from src.db import get_connection

SOURCE = "binance"


def find_date_gaps(conn, coin, source=SOURCE):
    """Pairs of consecutive stored dates that are more than one day apart."""
    return conn.execute(
        """
        SELECT prev_date, date FROM (
            SELECT date, LAG(date) OVER (ORDER BY date) AS prev_date
            FROM prices WHERE coin = ? AND source = ?
        )
        WHERE prev_date IS NOT NULL AND julianday(date) - julianday(prev_date) > 1
        """,
        (coin, source),
    ).fetchall()


def find_open_gaps(conn, coin, tolerance, known=(), source=SOURCE):
    """Days whose open differs from the previous day's close by more than tolerance.

    The open is the first trade after 00:00 UTC and the previous close the last trade
    before it, so they are normally within a fraction of a percent. A larger jump
    points to a missing or corrupted candle. Dates in `known` are documented exceptions.
    """
    rows = conn.execute(
        """
        SELECT date, prev_close, open FROM (
            SELECT date, open, LAG(close) OVER (ORDER BY date) AS prev_close
            FROM prices WHERE coin = ? AND source = ?
        )
        WHERE prev_close IS NOT NULL
        """,
        (coin, source),
    ).fetchall()
    known = set(known)
    return [
        (date, prev_close, open_, abs(open_ - prev_close) / prev_close)
        for date, prev_close, open_ in rows
        if abs(open_ - prev_close) / prev_close > tolerance and date not in known
    ]


def find_ohlc_violations(conn, coin, source=SOURCE):
    """Dates where the candle is internally impossible or has missing values."""
    return [
        row[0]
        for row in conn.execute(
            """
            SELECT date FROM prices
            WHERE coin = ? AND source = ?
              AND (open IS NULL OR high IS NULL OR low IS NULL OR volume IS NULL
                   OR low <= 0 OR volume < 0
                   OR low > MIN(open, close) OR high < MAX(open, close))
            ORDER BY date
            """,
            (coin, source),
        )
    ]


def known_open_gaps(config, coin):
    return [str(g["date"]) for g in config.get("known_open_gaps") or [] if g["coin"] == coin]


def validate_coin(conn, coin, config):
    return {
        "coin": coin,
        "date_gaps": find_date_gaps(conn, coin),
        "open_gaps": find_open_gaps(
            conn, coin, config["continuity_tolerance"], known_open_gaps(config, coin)
        ),
        "ohlc_violations": find_ohlc_violations(conn, coin),
    }


def validate(config):
    with closing(get_connection(PROJECT_ROOT / config["db_path"])) as conn:
        return [validate_coin(conn, coin["ticker"], config) for coin in config["coins"]]


def main():
    results = validate(load_config())
    failed = False
    for r in results:
        problems = len(r["date_gaps"]) + len(r["open_gaps"]) + len(r["ohlc_violations"])
        failed |= problems > 0
        print(
            f"{r['coin']}: {'OK' if not problems else 'PROBLEMS'} "
            f"({len(r['date_gaps'])} date gaps, {len(r['open_gaps'])} open gaps, "
            f"{len(r['ohlc_violations'])} bad candles)"
        )
        for prev_date, date in r["date_gaps"]:
            print(f"    missing days between {prev_date} and {date}")
        for date, prev_close, open_, gap in r["open_gaps"]:
            print(f"    {date}: open {open_} vs previous close {prev_close} ({gap:.2%})")
        for date in r["ohlc_violations"]:
            print(f"    {date}: impossible or incomplete candle")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
