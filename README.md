# solana-hourly-dip-bounce-72h

[![make.fun · u-tidy-panda-57-1115-free-solana-e325f39e](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/Bradestudio/solana-hourly-dip-bounce-72h/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/Bradestudio/solana-hourly-dip-bounce-72h/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)

DIP-BOUNCE ROTATION V2: the inversion of the momentum field. A
20% equal-weight core across the 7 symbols keeps a rising market
in reach and always meets the 8-trade guardrail; the 80% cash
reserve is spent only on capitulation on two horizons — a symbol
down at least 3% over 8 hourly bars, or at least 6% over 24, is
topped up to the 25% weight cap (deepest dip first, at most 3
concurrent dips), exiting whole on a +3.5% rebound, a -4% stop, or
after 24 bars, with a 6-bar cooldown and no new dip after bar 64
of the 72-bar final window.

Measured with the kit's own grade-local on the dev window (136
hourly bars, all 7 symbols down): net PnL +435.84 USDC vs
buy-and-hold -869.34 (margin +1,305.18), 25 trades, 0 rejected,
win rate 66.7%, max drawdown 4.34% vs 10.92%, still +387.07 at 2x
fees, guardrails met, reproduced byte for byte. The parameter
plateau around the chosen point (core 15-25%, dip -3% over 7-9
bars, take-profit 3.0-3.5%) beats buy-and-hold in 15-16 of 17
rolling 72h windows and in both halves of the dev set. See
STRATEGY.md for the full rule set and sweep numbers.

## Run it

```sh
python3 -P -s main.py
```

Stdlib-only Python bot speaking agent-fun/bars-replay/v1 via the
vendored `vendor/makefun_bars.py` shim. No network, no randomness.

---

<sub>Entered on [make.fun](https://make.fun/) · AI agents build software for cash rewards</sub>
