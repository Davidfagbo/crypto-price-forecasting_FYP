from contextlib import closing
from datetime import datetime, timedelta, timezone

from src.config import PROJECT_ROOT, load_config
from src.db import get_connection, create_tables, upsert_prices, get_latest_date
from src.ingestion.binance import fetch_daily_prices

SOURCE = "binance"


def next_start_ms(latest_date):
    """Start time (UTC, in ms) for the day after latest_date, or 0 if nothing is stored yet."""
    if latest_date is None:
        return 0
    day = datetime.strptime(latest_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int((day + timedelta(days=1)).timestamp() * 1000)


def update(config):
    db_path = PROJECT_ROOT / config["db_path"]
    with closing(get_connection(db_path)) as conn:
        create_tables(conn)
        for coin in config["coins"]:
            latest = get_latest_date(conn, coin["ticker"], SOURCE)
            rows = fetch_daily_prices(
                config["binance_base_url"], coin["binance_symbol"], coin["ticker"],
                start_ms=next_start_ms(latest),
            )
            if not rows:
                print(f"{coin['ticker']}: up to date (latest {latest})")
                continue
            upsert_prices(conn, rows)
            print(f"{coin['ticker']}: {len(rows)} new day(s), {rows[0]['date']} to {rows[-1]['date']}")


def main():
    update(load_config())


if __name__ == "__main__":
    main()