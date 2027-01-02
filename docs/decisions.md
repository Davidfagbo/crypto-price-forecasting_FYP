# Decisions log

Design decisions, findings and limitations, recorded when they were made, for use in the report.

## 2027-01-02: CoinGecko cross-check (O1)

**Decision.** Binance daily candles (USDT pairs) are the primary data. CoinGecko daily USD prices are used only as an independent reference to check them, with the close difference measured as |CoinGecko - Binance| / Binance.

**Date alignment.** CoinGecko's daily price is a snapshot at 00:00 UTC, so the snapshot on day D is stored under day D-1, the Binance candle that closes at that moment. Confirmed by the first run: median difference of 0.070% to 0.092% per coin, far below a typical daily price move.

**Results of the first run (365 days per coin, 2026-01-02 to 2027-01-01, 1,825 comparisons).**

| Coin | Median difference | Max difference | Days over 2% |
|---|---|---|---|
| BTC | 0.074% | 3.624% (2026-02-22) | 1 |
| ETH | 0.070% | 4.320% (2026-02-22) | 1 |
| LTC | 0.076% | 3.455% (2026-02-22) | 2 (also 2026-01-18) |
| XRP | 0.092% | 2.921% (2026-03-07) | 2 (also 2026-02-22) |
| BNB | 0.076% | 4.120% (2026-02-22) | 1 |

7 of 1,825 comparisons (0.38%) exceeded 2%, on 3 dates. On each flagged coin-day, the CoinGecko price lies outside Binance's full low-high range for that day (e.g. BTC on 2026-02-22: Binance range 67,190 to 68,240, CoinGecko 65,190), so it cannot be a Binance closing price. Binance's data is consistent: on 2026-02-23 every coin opened exactly at its previous close. The errors are therefore attributed to the reference snapshot, not the Binance data. The most likely explanation is that the snapshot was taken late, after the next day's price drop had begun (CoinGecko's 2026-02-22 values sit inside Binance's 2026-02-23 range); this fits the numbers but is not proven.

**Systematic offset.** CoinGecko is below Binance on about 80% of days for BTC, ETH, LTC and BNB. This is consistent with USDT trading slightly under 1 USD (CoinGecko showed Tether at $0.9993 on 2027-01-02, matching the 0.07% median), but it is based on a single reading. XRP is above Binance more often (127 of 365 days) and runs about 1% high around early March 2026; the cause has not been investigated.

**Tolerance.** 2% (`crosscheck_tolerance`), about 25 times the normal difference. On this data it flags exactly the days where the reference price was impossible for Binance, and nothing else.

**Action.** No changes to the Binance data.

**Limitations.**
- Coverage: the CoinGecko Demo plan returns 1 year of daily history, so only 1,825 of 16,666 Binance coin-days (11%) are cross-checked (Binance history starts in 2017 for BTC and ETH). The rest relies on the continuity checks in the data tests.
- An aggregator reflects the wider market but its snapshot timing is less precise than an exchange's candle close, which is what produced the flagged days.
- USDT and USD are treated as equal; the small offset this causes is absorbed by the tolerance.

**Future work.** Add a second exchange's public price history (e.g. Kraken or Coinbase, subject to which of the five coins each lists) as a third source. It would cover the full history and settle disputed days by majority.

**Attribution.** CoinGecko's free plan requires attribution: credit CoinGecko as a data source in the README, the report and any dashboard.
