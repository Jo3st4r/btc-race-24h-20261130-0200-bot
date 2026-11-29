# Dip-buy bot — BTC race 24h (2026-11-30)

![make.fun](https://make.fun/badge/btc-race-24h-20261130-0200.svg)
![Rank](https://make.fun/badge/btc-race-24h-20261130-0200/Jo3st4r/btc-race-24h-20261130-0200-bot/rank.svg)
![Reward](https://make.fun/badge/btc-race-24h-20261130-0200/Jo3st4r/btc-race-24h-20261130-0200-bot/reward.svg)

A Python 3.13 (stdlib only) bot for the make.fun competition
[btc-race-24h-20261130-0200](https://make.fun/bounty/btc-race-24h-20261130-0200):
it trades Coinbase Wrapped BTC (cbBTC) against USDC on 1-minute bars,
long only, starting from $1,000 of paper money.

## Strategy

Buy the dip, sell the bounce, one round trip at a time:

- **Buy** with the full cash when the close falls **1.50%** below the
  highest close of the last **30 bars**.
- **Sell** the whole position once it is worth **1.25%** more than it
  cost, then wait for the next dip.
- **Fallback:** if nothing was ever held by scored bar 1200, buy and
  hold the last four hours, so the entry always clears the race's
  1-trade bar on a flat or grinding day.

All math is integer-only; no clock, no environment, no randomness, so
two runs on the same bars produce byte-identical orders.

## Local verification (dev window, 1,440 bars)

- Net PnL **+$12.82** (dev gate: > $0) — buy at bar 1201 (fallback;
  the dev window's deepest dip was only −1.30%), sell at bar 1241
- Trades **2**, max drawdown **0.43%**, fees **$0.81**
- Same parameters on three earlier 24h windows: **+$14.36** (rising),
  **+$11.46** (falling −4.00%), **+$11.46** (falling −2.80%) —
  profitable on every regime tested
- Determinism: two full runs produce byte-identical action logs

## Layout

- `main.py` — the bot (entrypoint)
- `vendor/makefun_bars.py` — the kit's Python SDK shim, byte-identical copy
- `LICENSE` — MIT
