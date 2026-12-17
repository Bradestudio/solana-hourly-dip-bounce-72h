# Strategy: dip-bounce rotation v2 (solana-bars-1h, 72h forward)

## Rules

1. **Core (20%)**: on the first tradable batch, buy an equal slice
   of every priced symbol, 20% of cash in total. This keeps upside
   participation if the forward window rises and guarantees the
   min-8-trades guardrail even in a calm window.
2. **Dip buys**: every bar before bar 64, any symbol down >= 3%
   over the last 8 hourly closes OR >= 6% over the last 24 (and
   not already a dip position, and past its 6-bar cooldown) is
   topped up to 25% of equity — the harness weight cap. Deepest
   8h dip first; at most 3 dip positions at once; minimum order
   200 USDC. No new dip at bar 64+: inside a 72-bar final window
   a bounce needs at least 8 bars to pay its fees.
3. **Dip exits**: a dip position sells whole (core slice included)
   on a +3.5% rebound from the decision close, a -4% stop, or
   after 24 bars, whichever comes first. Exits are evaluated
   before new buys, so proceeds fund later dips.
4. No breadth crash exit, no momentum redeploy, no
   bounce-confirmation tick, no staged averaging-down, no
   trailing/partial take-profit: in the sweep each whipsawed or
   gave back the fixed-target edge (confirmation tick: full-window
   simulation fell from +429 to -100; staged adds: to -60).

## Why inversion, and what v2 changed

Hourly memecoin bars mean-revert after capitulation more reliably
than they trend over 72 hours; the bot buys the capitulation and
sells the bounce instead of chasing strength. V2 is the best
version of our own v1 dip-bounce (dev net +256.85, margin
+1,126.19), diagnosed, not copied: the dip lookback moved 6h ->
8h (k=3-4 collapsed, k=8 won in both halves and on the mirrored
path), a second slow horizon (-6%/24h) catches capitulation the
fast signal misses, the core shrank 30% -> 20% (less drag in a
falling window, still enough to participate in a rising one), the
take-profit widened +3% -> +3.5%, and late-window dip entries
were cut off at bar 64.

## Measured (kit grade-local, dev window, 136 hourly bars)

- Net PnL **+435.84 USDC** vs buy-and-hold **-869.34**
  (margin **+1,305.18**); at 2x fees still +387.07.
- 25 trades, 7 symbols, 0 rejected, win rate 66.7%.
- Max drawdown **4.34%** vs buy-and-hold 10.92%; guardrails met.
- Two executions reproduced byte for byte (deterministic).

## Sweep robustness (local simulator, same dev bars/fees)

Simulator calibrated against grade-local (buy-and-hold -858 sim
vs -869 actual; v1 +317 sim vs +257 actual) and used only for
relative ranking of variants.

- Chosen point: core 20%, dip -3%/8h or -6%/24h, TP +3.5%, stop
  -4%, hold 24h, max 3 dips, cutoff bar 64 → simulation
  full-window +493, rolling 72h windows beat buy-and-hold
  **16/17**, median 72h PnL +56.4, median margin +332.2.
- Split halves: first 68 bars margin +1,149, second 68 bars
  +69.4 PnL (margin +304.0) — positive in both, unlike v1's
  second half (-31.0).
- Plateau, not a spike: core 15/20/25%, lookback 7/8/9 bars,
  take-profit 3.0/3.5%, hold 24/30 bars all beat buy-and-hold in
  15-16/17 rolling windows. Threshold -2.8%/-3.2% and stop
  -3.5%/-5% stay positive full-window. The centre was chosen
  over edge maxima to avoid overfitting one parameter.
- Mirrored (uptrend) path: median rolling 72h PnL +67.9, beats
  buy-and-hold in 8/17 windows; a pure buy-and-hold still wins a
  strong uninterrupted uptrend — accepted trade-off, since the
  prize gate is beating buy-and-hold and capitulation entries
  are where the margin is.
