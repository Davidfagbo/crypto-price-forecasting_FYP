# Crypto Price Forecasting

A machine learning system that forecasts the daily closing prices of five cryptocurrencies (BTC, ETH, LTC, XRP, BNB) up to 21 days ahead. It compares two types of forecasting model against a simple baseline, with every result tested in time order.

This is my Final Year Project for the BSc (Hons) Data Science and Artificial Intelligence at the University of Portsmouth (PJE40).

> **Not financial advice.** Forecasts from this project are experimental and for research only.

## Status

| Part | Objective | Status |
| --- | --- | --- |
| Project skeleton, tests and CI | O7, O8 | Done |
| Data collection | O1 | Done |
| Leak-free features | O2 | Planned |
| Model training | O3 | Planned |
| Evaluation against baseline | O4 | Planned |
| Forecast API | O5 | Planned |
| Scheduled retraining and monitoring | O6 | Planned |

## Requirements

- Python 3.12
- Docker (optional, to run in a container)

## Setup

```bash
git clone https://github.com/Davidfagbo/crypto-price-forecasting_FYP.git
cd crypto-price-forecasting_FYP
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Running the tests

```bash
pytest
```

Tests also run automatically on every push through GitHub Actions.

## Running with Docker

```bash
docker build -t fyp .
docker run fyp
```

## Project structure

```
config/settings.yaml   Coins, database path and other settings
src/db.py              SQLite database access
src/ingestion/         Binance and CoinGecko clients, backfill, daily update, cross-check, data checks
docs/decisions.md      Design decisions, findings and limitations
data/                  Local SQLite database (not committed)
tests/                 Automated tests
```

## Data sources

- **Binance** public market data: daily price and volume history (main source)
- **CoinGecko** free API: cross-check of recent prices (last 365 days). Price data provided by [CoinGecko](https://www.coingecko.com).

API keys go in a `.env` file in the project root, which is not committed.

## Collecting and checking the data

```bash
python -m src.ingestion.backfill     # full history, first run only
python -m src.ingestion.update       # fetch new days since the last run
python -m src.ingestion.crosscheck   # compare the last 365 days with CoinGecko
python -m src.ingestion.validate     # gaps, continuity and candle checks
```