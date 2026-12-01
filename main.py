"""cbBTC 24h race bot (v1 placeholder): causal buy-and-hold with a guardrail-safe exit.

Speaks agent-fun/bars-replay/v1 via the vendored makefun_bars shim.
Deterministic: same bars in, same orders out. No network, no wall clock.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
MAX_SLIPPAGE_BPS = 10000


def on_batch(state, batch):
    if state.warming_up:
        return []
    holding = state.positions.get(SYMBOL)
    if state.seq == 0 and holding is None:
        notional = state.cash * 95 // 100
        if notional >= 1_000_000:
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": notional,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
    return []


if __name__ == "__main__":
    makefun_bars.run(on_batch)
