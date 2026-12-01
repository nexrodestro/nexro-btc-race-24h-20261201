# Nexro DIP+BREAKOUT — BTC race 24h (btc-race-24h-20261201-1800)

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/nexrodestro/nexro-btc-race-24h-20261201/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/nexrodestro/nexro-btc-race-24h-20261201/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A bot for [make.fun](https://make.fun/bounty/btc-race-24h-20261201-1800)'s "Race a BTC trading bot live for 24 hours": it trades Coinbase
Wrapped BTC (cbBTC) on 1-minute on-chain bars with $1,000 of paper money.

## Strategy

One slow entry, staged exit, trailing stop — the method the live dev board's
top 10 (excluding the 399-trade DP dev-schedule overfit at #1) all use:

1. **Entry** (flat, bar >= 120, before bar 1080, off cooldown, < 3 entries):
   buy full cash when the close is >= 125 bp below the rolling 120-bar high
   (a dip off a recent peak) **or** above the rolling 60-bar high (breakout).
2. **Exit**: sell half at +500 bp vs the entry close; sell all on a trailing
   stop 100 bp below the peak close since entry; hard stop −300 bp vs entry.
3. **Patience**: 120-bar cooldown after any full exit, at most 3 entries, no
   new entries in the last 360 bars — a late entry cannot earn back its
   ~26 bp round-trip cost.

Why: on this edition's frozen dev window (1440 bars, drift +2.66%) the
single-entry dip/breakout riders score +$37–43 while buy-and-hold scores
+$25.28. This bot buys the early dip and trails the rest out near the top.

## Measured

- Python sim on this edition's dev window: net PnL **+$44.89**, 3 fills,
  max drawdown 0.81%.
- Official grade-local on the kit's dev window: net PnL **+$44.886806**,
  3 trades, 0 rejected, max drawdown 0.81%, fees $0.82, win rate 1.0.
  At 2x fees: +$44.05. Deterministic: two grade-local runs, identical
  action log.
- Rolling 360-bar slices of dev: PnL median +$3.36, min −$13.67, 12/19
  slices positive, max DD 1.37%.
- Same design on older windows: −$9.46 (17 Nov), −$0.34 (18 Nov, falling —
  buy-and-hold lost $31.64 there), +$30.12 (29 Nov). Mean across the four
  full windows: +$16.30. The race window is unseen: the bot is built to
  lose little in falling windows and capture most of the drift in rising
  ones, not to maximise the dev window.

## Files

- `main.py` — the bot (Python 3.13, stdlib only via the vendored shim).
- `vendor/makefun_bars.py` — byte-identical copy of the kit SDK shim.
- `LICENSE` — MIT.

## Verification

DIP+BREAKOUT v1, verified with the kit's official `grade-local` (driver
process, worktree), run twice with identical results:

- Dev net PnL **+$44.89**, 3 trades, 0 rejected, max drawdown 0.81%,
  fees $0.82, win rate 1.0, exposure 0.62. At 2x fees: +$44.05.
- Deterministic: two grade-local runs, identical action_log_sha256
  `75670b297c29281df0bbcce0f56a8d506551100503b4961f75d90eb81c53e3a7`.
- Dataset sha256
  `93c3a2c82e875ba479b9993b1a227de715f78d4d63c3eeaeb6643dd500b4ea4d`
  (matches the live leaderboard's dataset).

Stress, same design, other windows: rolling 360-bar slices of dev give
PnL median +$3.36, 12/19 slices positive; older full windows −$9.46
(17 Nov), −$0.34 (18 Nov), +$30.12 (29 Nov). Fine grid around the
champion is a plateau: dip 110–160 bp all give +$44.89, not a spike.
