# DIP+BREAKOUT trend rider — BTC race on 1-minute bars (btc-race-24h-20261201-1800).
# Pot $100, top 50 paid (#1 $20 ... #15-50 $1). Free entry, paper money only.
# Deadline Thu 3 Dec 2026 01:00 WIB (2026-12-02T18:00:00Z). Race window 24h
# from 01:15 WIB Thu 3 Dec. Race bar: >=1 trade, max drawdown <=25%.
#
# What the measurements said (Python sim on this edition's frozen dev window,
# fill model validated against official grade-local to micro-USDC on the v3
# twin; window 1440 bars, drift +2.66%, mean |per-bar return| 4.6 bps):
#   buy-and-hold                       +$25.28, 1 fill, DD 1.94% — the drift
#   BO N120 tr100 (120-bar breakout)   +$36.78, 2 fills, DD 1.22%
#   DIP d100 x500 (dip + staged exit)  +$39.91, 3 fills, DD 1.26%
#   HYB d125 x500 t100 (SHIPPED)       +$44.89, 3 fills, DD 0.81%
# Live dev board (158 finished, 157 positive, checked 2 Dec 01:26 WIB):
#   #1 +$140.00, 399 trades — DP-optimal dev schedule, dev-window overfit,
#   deliberately NOT copied. #2-#10 +$36.80-42.50, 1-7 trades, DD 0.9-1.9%:
#   slow breakout / dip + trailing stop, mostly flat. #50 cutoff +$23.60.
# This bot copies THAT method: one slow entry, staged exit, trailing stop.
#
# Design (all integer arithmetic, closes only — no clock, no randomness):
#   ENTRY (flat, bar >= 120, < 1080, off cooldown, < 3 entries): buy full cash
#     when the close is >= 125 bp below the rolling 120-bar high (a dip off a
#     recent peak) OR above the rolling 60-bar high (breakout). The dip and the
#     breakout are the same trade: buy the trend after a pullback, or buy the
#     trend breaking out — whichever comes first.
#   EXIT (long): sell half at +500 bp vs the entry close; sell all on a
#     trailing stop 100 bp below the peak close since entry; hard stop -300 bp
#     vs entry. 120-bar cooldown after any full exit; at most 3 entries.
#   No new entries after bar 1080: a late entry has too little time to earn
#     back its ~26 bp round-trip cost.
#   On the dev window the shipped config buys the early dip at bar 159
#   (~$58,278), sells half at bar 934 (~$61,176), trails the rest out at
#   bar 1175 (~$60,710): +$44.89, 3 fills, DD 0.81% — above the live #2.
#
# Stress (same config, rolling 360-bar slices of dev + older windows):
#   r360 PnL median +$3.36, min -$13.67, 12/19 slices positive, DD max 1.37%
#   17 Nov +$1.07 window: -$9.46 | 18 Nov (falling, B&H -$31.64): -$0.34
#   29 Nov: +$30.12. Mean across the four full windows: +$16.30.
#   The bot loses little in falling windows (trailing stop + hard stop +
#   cooldown + entry cutoff) and captures most of the drift in rising ones.
#   The race window is unseen: robustness, not dev maximisation, is the point.
#   Fine grid around the champion is a plateau (dip 110-160 bp all +$44.89),
#   not a spike; tighter trail (75 bp) collapses to +$24.24, looser (125 bp)
#   to +$43.64 — 100 bp is the measured middle.
#
# Deterministic: bar closes + bar count only. No clock, no environment, no
# randomness, no network, no files. At most one order per reply.
"""Entry: dip 125bp off 120-bar high or 60-bar breakout, full cash.
Exit: half at +500bp, rest on 100bp trailing stop, -300bp hard stop.
Cooldown 120 bars, max 3 entries, no entries after bar 1080."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
BPS = 10000
DIP_BPS = 125          # dip below rolling 120-bar high to enter
DIP_SPAN = 120
BO_SPAN = 60           # breakout above rolling 60-bar high to enter
EXIT_BPS = 500         # sell half at +500 bp vs entry close
TRAIL_BPS = 100        # sell all 100 bp below peak close since entry
STOP_BPS = 300         # hard stop 300 bp below entry close
COOLDOWN = 120         # bars after a full exit before re-entering
MAX_ENTRIES = 3
ENTRY_CUTOFF = 1080    # no new entries in the last 360 bars
MAX_SLIPPAGE_BPS = 200  # dev max open-vs-prev-close move is 24 bp; fill is
                        # ~16 bp over the open at full size — 200 never binds

t = -1                 # tradable CBBTC bars seen so far
closes = []            # closes of bars seen so far, ints (price_scale 5)
in_pos = False
entry = 0              # entry reference: close of the entry bar
peak = 0               # highest close since entry
took_partial = False
entries = 0
cool_until = -1


def on_batch(state, batch):
    global t, in_pos, entry, peak, took_partial, entries, cool_until
    if state.warming_up:
        return []
    bar = None
    for b in batch["bars"]:
        if b["symbol"] == SYMBOL:
            bar = b
            break
    if bar is None:
        return []
    t += 1
    close = int(bar["c"])
    closes.append(close)
    holding = state.positions.get(SYMBOL)
    qty = holding.qty if holding is not None else 0

    if not in_pos:
        if qty > 0:
            # A buy filled that this run's flags missed (should not happen):
            # adopt the position rather than doubling down.
            in_pos = True
            entry = close
            peak = close
            return []
        if t < DIP_SPAN or t >= ENTRY_CUTOFF:
            return []
        if t < cool_until or entries >= MAX_ENTRIES:
            return []
        hi_dip = max(closes[t - DIP_SPAN:t])
        hi_bo = max(closes[t - BO_SPAN:t])
        dip = close * BPS <= hi_dip * (BPS - DIP_BPS)
        breakout = close > hi_bo
        if dip or breakout:
            if state.cash < 1_000_000:
                return []
            in_pos = True
            entry = close
            peak = close
            took_partial = False
            entries += 1
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": state.cash,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    # In position: track peak, exits.
    if close > peak:
        peak = close
    if qty <= 0:
        # Position gone without this run deciding the exit (flattened or
        # rejected): reset so the entry logic can run again after cooldown.
        in_pos = False
        cool_until = t + COOLDOWN
        return []
    if not took_partial and close * BPS >= entry * (BPS + EXIT_BPS):
        took_partial = True
        q = qty // 2
        if q > 0:
            return [{"side": "sell", "symbol": SYMBOL, "qty": q,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    if close * BPS < peak * (BPS - TRAIL_BPS):
        in_pos = False
        cool_until = t + COOLDOWN
        return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    if close * BPS < entry * (BPS - STOP_BPS):
        in_pos = False
        cool_until = t + COOLDOWN
        return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
