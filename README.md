# Crypto Price Forecasting

A machine learning system that forecasts the daily closing prices of five cryptocurrencies (BTC, ETH, LTC, XRP, BNB) up to 21 days ahead. It compares two types of forecasting model against a simple baseline, with every result tested in time order.

This is my Final Year Project for the BSc (Hons) Data Science and Artificial Intelligence at the University of Portsmouth (PJE40).

> **Not financial advice.** Forecasts from this project are experimental and for research only.

## Status

| Part | Objective | Status |
| --- | --- | --- |
| Project skeleton, tests and CI | O7, O8 | Done |
| Data collection | O1 | In progress |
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
src/data/              Data collection: Binance and CoinGecko clients, database, backfill and updates
data/                  Local SQLite database (not committed)
tests/                 Automated tests
```

## Data sources

- **Binance** public market data: daily price and volume history (main source)
- **CoinGecko** free API: cross-check of recent prices (last 365 days)

API keys go in a `.env` file in the project root, which is not committed.