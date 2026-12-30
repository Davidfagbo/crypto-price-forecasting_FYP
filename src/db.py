import sqlite3
from pathlib import Path

# Opens the SQLite file and creates the data folder if it's missing.
# Take db_path from settings.yaml, not hardcoded
def get_connection(db_path):

    # Create the parent directory if it doesn't exist
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def create_tables(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prices (
            coin    TEXT NOT NULL,
            date    TEXT NOT NULL,   -- 'YYYY-MM-DD', UTC
            source  TEXT NOT NULL,   -- 'binance' or 'coingecko'
            open    REAL,
            high    REAL,
            low     REAL,
            close   REAL NOT NULL,
            volume  REAL,
            PRIMARY KEY (coin, date, source)
        );
    ''')
    conn.commit()

def upsert_prices(conn, rows):
    conn.executemany('''
        INSERT INTO prices (coin, date, source, open, high, low, close, volume)
        VALUES (:coin, :date, :source, :open, :high, :low, :close, :volume)
        ON CONFLICT(coin, date, source) DO UPDATE SET
            open=excluded.open, high=excluded.high, low=excluded.low,
            close=excluded.close, volume=excluded.volume
    ''', rows)
    conn.commit()

def get_latest_date(conn, coin, source):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT MAX(date) FROM prices
        WHERE coin = ? AND source = ?
    ''', (coin, source))
    result = cursor.fetchone()
    return result[0]