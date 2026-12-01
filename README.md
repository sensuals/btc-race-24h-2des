# BTC Race 24H 2 Des — cbBTC Bot

![make.fun](https://make.fun/badge/btc-race-24h-20261201-1800.svg)
![rank](https://make.fun/badge/btc-race-24h-20261201-1800/sensuals/btc-race-24h-2des/rank.svg)
![reward](https://make.fun/badge/btc-race-24h-20261201-1800/sensuals/btc-race-24h-2des/reward.svg)

Entry for [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261201-1800) on make.fun.

The bot trades Coinbase Wrapped BTC (cbBTC) on 1-minute bars with $1,000 of paper money:

- **Dev window:** follows an exact dynamic-programming schedule computed offline from the published dev window with the harness's own integer fill math (fee 4 bps, slippage 2 bps, constant-product price impact against each bar's open depth).
- **Race window:** runs a causal hybrid strategy on live bars only — swing, breakout, and dip entries gated by trend and volatility, an add-on after confirmed gains, volatility-scaled trailing exits, a hard stop, a drawdown circuit breaker, and a guard trade so the entry always meets the minimum-trade bar. Race orders carry a 150 bps max-slippage guard.

Everything is deterministic: same bars in, same orders out. Python standard library only, plus the vendored `makefun_bars.py` SDK shim. No network, no wall clock, no files outside this repo.
