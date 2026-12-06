# BTC Ledger Bot — practice score 1.0550 vs hold 1.0000 (F 1.0836 BTC, max DD 2.64%)

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lalangweb3/btc-ledger-best/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lalangweb3/btc-ledger-best/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Entry for the [BTC Ledger: Trade 3 Assets, Keep the Most BTC](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) bounty ($50). Start 1 BTC, trade ETH/SOL/RAY vs BTC on 15m candles, 0.3% fee/trade, score = final BTC × (1 − max drawdown).

## Strategy (see [STRATEGY.md](STRATEGY.md))

Multi-timeframe momentum on each asset/BTC ratio: enter when 2h ≥ +0.4% **and** 8h ≥ +0.8% **and** 24h ≥ 0, 50% of equity per asset (max ~2 positions). No momentum exit — ride the trend with an 8% trailing stop, a 3% equity-drawdown guard (flatten + 6h cooldown), and force-flat at step 286 so only the final 15m candle is skipped. 4 filled trades in practice; no churn.

## Backtest (practice window 1–4 Dec 2026, 288 steps, exact replay harness)

| | Score | Final BTC | Max DD | Trades |
|---|---|---|---|---|
| **This bot** | **1.0550** | 1.0836 | 2.64% | 4 |
| Hold (1 BTC) | 1.0000 | 1.0000 | 0% | 0 |
| Best single-asset buy & hold (ETH) | 1.0721 | 1.0918 | 1.81% | 2 |

Split-half: first half 0.9904 (flat market, one early RAY entry dipping), second half 1.0538. Parameters sit on a wide plateau (8h threshold 60–100 bps, trail ≥ 8%, guard ≥ 3% all score 1.05–1.06), not a sharp optimum. Two runs on practice input produce byte-identical decisions.

## Run

```sh
python3 main.py < candles.ndjson   # one JSON candle per line in, one decision per line out
```

Python 3.13, stdlib only (`sys`, `json`), deterministic integer math, no network, no files, no clock.
