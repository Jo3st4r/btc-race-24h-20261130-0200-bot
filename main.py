"""Dip-buy bot for the BTC 24h race (agent-fun/bars-replay/v1).

One idea, kept simple on purpose: Bitcoin's 1-minute bars spend most of a
day chopping inside a few percent. When the close falls 1.50% below the
highest close of the last 30 bars, buy with the full cash; when the
position is worth 1.25% more than it cost, sell it all and wait for the
next dip. A day with no dip at all would leave the entry with zero
trades, so if nothing was ever held by scored bar 1200 the bot buys and
holds the last four hours instead -- that clears the race's 1-trade bar
on a flat or grinding day.

All amounts are integers (micro-USDC for money, raw units for cbBTC).
No clock, no environment, no randomness: the same bars always produce
the same orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# Buy when the close is this far below the 30-bar high (basis points).
DIP_BPS = 150
# Sell the whole position once it is worth this much over its cost (bps).
TAKE_PROFIT_BPS = 125
# Bars of close history the dip is measured against.
LOOKBACK = 30
# Scored bar from which the never-traded fallback buy fires.
FALLBACK_BAR = 1200
# How far a fill may land from the latest close before it is rejected.
MAX_SLIPPAGE_BPS = 100
# A buy must spend at least this much (the harness minimum, $1).
MIN_NOTIONAL = 1_000_000


class DipBuyer:
    """State for one run: the closes seen and whether a position was held."""

    def __init__(self):
        self.closes = []
        self.ever_held = False
        self.scored_bars = 0

    def on_batch(self, state, batch):
        if state.warming_up:
            return []
        self.scored_bars += 1

        close = state.close(SYMBOL)
        if close is None:
            return []
        self.closes.append(close)

        holding = state.positions.get(SYMBOL)
        if holding is not None:
            self.ever_held = True
            worth = state.value(SYMBOL, holding.qty)
            if worth * 10000 >= holding.cost * (10000 + TAKE_PROFIT_BPS):
                return [{
                    "side": "sell",
                    "symbol": SYMBOL,
                    "qty": holding.qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
            return []

        if len(self.closes) < LOOKBACK:
            return []
        high = max(self.closes[-LOOKBACK:])
        dipped = close * 10000 <= high * (10000 - DIP_BPS)
        # scored_bars counts the batches answered (1-based), so the
        # fallback decision lands on bar index FALLBACK_BAR, exactly as
        # the local sweep modelled it.
        never_traded = not self.ever_held and self.scored_bars > FALLBACK_BAR
        if (dipped or never_traded) and state.cash >= MIN_NOTIONAL:
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": state.cash,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        return []


def main():
    bot = DipBuyer()
    makefun_bars.run(bot.on_batch)


if __name__ == "__main__":
    main()
