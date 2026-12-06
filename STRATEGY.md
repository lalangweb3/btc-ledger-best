# STRATEGY.md — how this bot decides

Goal: maximise `score = final BTC × (1 − max drawdown)`. Profit only comes
from alts outperforming BTC, and drawdown is as costly as lost profit, so the
bot trades rarely, only with the trend, and cuts exposure fast when equity
falls. One independent state machine per asset (ETH/SOL/RAY); the bot
self-simulates fills (next-open, 0.3% fee) so sizing never asks for cash it
does not have.

## Signal (per asset, on close of each 15m candle)

Momentum of the asset/BTC price ratio, in basis points vs N candles ago:

- `m8` = close vs 8 candles ago (2h), `m32` = vs 32 (8h), `m96` = vs 96 (24h)

**Enter** (only if not holding that asset) when all three confirm:

- `m8 ≥ +40` (+0.4%) **and** `m32 ≥ +80` (+0.8%) **and** `m96 ≥ 0`

The 24h leg keeps the bot out of flat/choppy markets; the 2h/8h legs require
the move to be actually under way, not a single-candle spike. No entry is
taken after step 280 (a buy that late cannot earn back its 0.3% fee).

## Sizing

- **Buy 50% of total equity** per asset. Cash-capped: if pending orders
  already claim the cash, the size shrinks to what is actually available,
  and below 20% of equity the bot holds instead (min-trade rule).
- In practice at most ~2 positions are open at once (50% + ~50%); the third
  asset only gets in if a slot frees up. No pyramiding into the same asset.

## Exit / stop

- **No momentum exit.** Once in, the bot rides the trend to the end of the
  window; 15m-noise exits were the biggest leak in backtests (each round
  trip costs 0.6% in fees and re-entry lags the trend).
- **Trailing stop: 8%** below the highest close since entry. Wide on
  purpose — 15m volatility is ~0.3–0.5%, so 8% only fires on a real reversal
  or crash, not on noise.
- **Equity drawdown guard: 3%.** If total equity falls ≥3% from its peak,
  sell everything held and sit out for 24 steps (6h cooldown). This is the
  main defence of the `(1 − DD)` factor in a crash.
- **Force-flat at step 286** (of 288): sell all holdings; the fills land at
  the open of the final step, so only the last 15m candle is skipped. A
  last-candle dump would hit both final BTC *and* drawdown, while the
  upside of one candle is ~0.3% on average — skipping it is cheap insurance.

## End-of-window behaviour

- Steps 280–285: no new buys; open positions are held (trailing stop and
  guard still active).
- Step 286: sell 100% of every position.
- Step 287: no orders (they could not fill); the protocol liquidates any
  residue at the final close with fee.

## What it does not do

No leverage, no shorting, no prediction of BTC itself (no BTC line is ever
sent), no randomness, no wall clock, no network, no files. All arithmetic is
exact integer math on pBTC values, so two runs on the same candles give
identical decisions.
