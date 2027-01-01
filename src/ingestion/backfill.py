from contextlib import closing

from src.db import get_connection, create_tables, upsert_prices
from src.ingestion.binance import fetch_daily_prices

from src.config import PROJECT_ROOT, load_config

def backfill(config):
    db_path = PROJECT_ROOT / config["db_path"]
    with closing(get_connection(db_path)) as conn:
        create_tables(conn)
        for coin in config["coins"]:
            rows = fetch_daily_prices(
                config["binance_base_url"], coin["binance_symbol"], coin["ticker"]
            )
            if not rows:
                print(f"{coin['ticker']}: no rows returned")
                continue
            upsert_prices(conn, rows)
            print(f"{coin['ticker']}: {len(rows)} days, {rows[0]['date']} to {rows[-1]['date']}")


def main():
    backfill(load_config())


if __name__ == "__main__":
    main()
