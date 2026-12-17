"""Dip-bounce rotation v2 for solana-bars-1h (72h forward window).

Inversion of the momentum field: instead of chasing strength, keep
a small 20% equal-weight core across the 7 symbols so a rising
market is not missed and the 8-trade guardrail is always met, then
spend the cash reserve only on capitulation on two horizons: a
symbol down at least 3% over 8 hourly bars, or at least 6% over 24
bars, is topped up to the 25% weight cap (deepest 8h dip first, at
most 3 dip positions). Each dip exits whole on a +3.5% rebound, a
-4% stop, or after 24 bars, with a 6-bar cooldown. No new dip is
opened at bar 64 or later: inside a 72-bar final window a bounce
needs at least 8 bars to pay its fees. No breadth crash exit, no
strength-chasing redeploy, no bounce-confirmation tick: all three
whipsawed in the sweep.

Chosen at the centre of a plateau, not a spike: core 15-25%, dip
lookback 7-9 bars at -3%, take-profit 3.0-3.5% and hold 24-30 bars
all beat buy-and-hold in 15-16 of 17 rolling 72h windows of the
136-bar dev set, in both halves of it. Stdlib only, deterministic,
no network; wide slippage bounds keep fills reproducible.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

INIT_FRAC = 0.20      # equal-weight core across all symbols
DIP_K = 8             # fast lookback bars for the dip signal
DIP_THR = 0.03        # buy when down >= 3% over DIP_K bars
SLOW_K = 24           # slow lookback bars (second horizon)
SLOW_THR = 0.06       # or down >= 6% over SLOW_K bars
WEIGHT = 0.25         # per-symbol cap (harness max_weight_bps)
MAX_DIPS = 3          # concurrent dip positions
TAKE_PROFIT = 0.035   # exit dip at +3.5% from decision close
STOP = 0.04           # exit dip at -4% from decision close
HOLD_BARS = 24        # time stop for dip positions
COOLDOWN = 6          # bars before re-buying an exited symbol
LATE_CUTOFF = 64      # no new dip with < 8 bars left in a 72h window
MAX_SLIPPAGE_BPS = 10_000

history = {}
state = {"started": False, "dips": {}, "cool_until": {}}


def ret(closes, k):
    if len(closes) <= k or closes[-1 - k] <= 0:
        return None
    return closes[-1] / closes[-1 - k] - 1.0


def on_batch(state_, batch):
    symbols = [s["symbol"] for s in state_.hello["symbols"]]
    for s in symbols:
        c = state_.close(s)
        if c is not None:
            history.setdefault(s, []).append(c)
    if state_.warming_up:
        return []
    seq = batch["seq"] - state_.warmup_bars
    # Initial core: 20% equal-weight, mirroring a slice of buy-and-hold.
    if not state["started"]:
        priced = [s for s in symbols if state_.close(s) is not None]
        if not priced:
            return []
        state["started"] = True
        slice_ = int(state_.cash * INIT_FRAC) // len(priced)
        return [{"side": "buy", "symbol": s, "notional_quote_units": slice_,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS} for s in priced]
    # Dip exits first: rebound, stop, or time stop sells the whole
    # position (core slice included); proceeds fund later dips.
    sells = []
    for s in sorted(state["dips"]):
        pos = state_.positions.get(s)
        if pos is None:
            del state["dips"][s]
            continue
        entered_seq, entry_close = state["dips"][s]
        gain = history[s][-1] / entry_close - 1.0
        if gain >= TAKE_PROFIT or gain <= -STOP or seq - entered_seq >= HOLD_BARS:
            sells.append({"side": "sell", "symbol": s, "qty": pos.qty,
                          "max_slippage_bps": MAX_SLIPPAGE_BPS})
            del state["dips"][s]
            state["cool_until"][s] = seq + COOLDOWN
    if sells:
        return sells
    # Dip buys: deepest 8h drop first, top up to the 25% cap. A
    # capitulation on either horizon qualifies; ranking stays on
    # the fast horizon so a slow bleed never outbids a fresh crash.
    if len(state["dips"]) >= MAX_DIPS or seq >= LATE_CUTOFF:
        return []
    cands = []
    for s in symbols:
        if s in state["dips"] or seq < state["cool_until"].get(s, 0):
            continue
        fast = ret(history[s], DIP_K)
        slow = ret(history[s], SLOW_K)
        if (fast is not None and fast <= -DIP_THR) or \
                (slow is not None and slow <= -SLOW_THR):
            cands.append((fast if fast is not None else 0.0, s))
    cands.sort()
    orders = []
    cash = state_.cash
    target = int(state_.equity * WEIGHT)
    for _, s in cands:
        if len(state["dips"]) + len(orders) >= MAX_DIPS:
            break
        held = state_.positions.get(s)
        cur = state_.value(s, held.qty) if held else 0
        amt = min(target - cur, int(cash * 0.98))
        if amt > 200_000_000:  # > 200 USDC in quote units
            orders.append({"side": "buy", "symbol": s,
                           "notional_quote_units": amt,
                           "max_slippage_bps": MAX_SLIPPAGE_BPS})
            cash -= amt
            state["dips"][s] = (seq, history[s][-1])
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
