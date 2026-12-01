# Official dev grade — btc-race-24h-20261201-1800

Kit: `kit/btc-race-24h-20261201-1800-kit/` (kit.tar.gz verified: all 29 files
match the kit manifest sha256; dataset sha256
93c3a2c82e875ba479b9993b1a227de715f78d4d63c3eeaeb6643dd500b4ea4d).

Command (both runs):
`node kit/btc-race-24h-20261201-1800-kit/cli/makefun.mjs grade-local --kit kit/btc-race-24h-20261201-1800-kit --bot repo --driver process`
(python3.13 from ~/bin on PATH; no docker on this machine.)

## Run 1 (grade1.log) and run 2 (grade2.log) — identical

- status: finished
- net PnL: **+$44.886806 USDC** (return 0.044886806)
- trades: 3, win rate 1.0, max drawdown 0.008115552 (0.81%)
- exposure 0.621871377, sharpe 0.060256954, 0 rejected
- fees $0.818123; at 2x fees net PnL +$44.052780
- guardrails met (trades ok, symbols ok, drawdown ok)
- action_log_sha256: 75670b297c29281df0bbcce0f56a8d506551100503b4961f75d90eb81c53e3a7
- L1 regrade: reproduced byte for byte
- Sim prediction (sim/sweep2.py + sweep3.py champion, HYB d125 x500 t100
  cut1080): +$44.89 / 3 fills / DD 0.81% — the implementation is faithful.

Live dev board at build time (2 Dec 01:26 WIB, 91 finished entries):
#1 +$140.00 / 399 trades (DP dev-schedule, overfit, not copied);
#2 +$42.50 / 5 trades; #10 +$36.80 / 2 trades; #50 cutoff +$23.60.
This entry's +$44.89 would sit #2 on the dev board.
Dev gate: +$44.89 > $0 PASS. Race bar: 3 trades >= 1, DD 0.81% <= 25% PASS.
