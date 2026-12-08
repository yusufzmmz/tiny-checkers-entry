# Tiny Checkers — a checkers engine in under 4 KB of Python

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/yusufzmmz/tiny-checkers-entry/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/yusufzmmz/tiny-checkers-entry/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An English draughts (8x8 checkers) engine for the make.fun bounty
"tiny-checkers-01-run-20261201", packed into a single `main.py` of
3,146 bytes (limit 4,096). The file is the kit's makefun-compress/v1
stub: the readable engine source in `engine.py` (7,102 bytes) is
LZMA-compressed inside it, produced by
`node cli/makefun.mjs compress engine.py --out main.py`.

The engine:

- Board packed into one 128-bit integer (four 32-bit planes: black/white
  men and kings), with precomputed step/jump tables.
- Alpha-beta search with PVS, a transposition table, killer moves and a
  history table; captures are extended until the position is quiet, so a
  leaf is never a position with a capture to make.
- Move ordering by transposition-table move, MVV-LVA captures, crowning,
  killers and history.
- Evaluation: material (man 100, king 175), piece-square tables for men
  and kings, and an endgame term that rewards the side ahead in material
  as pieces come off.
- A fixed node budget of 10,000 expansions per move, shaped only by
  deterministic counts (game number, move number, nodes already spent in
  the game, piece count) — never by any clock — so every move is a pure
  function of the position and the trial seed, and the 360-second trial
  clock is never spent out.

Local practice-trial results (kit practice instances, 1 CPU, this
session's deterministic house draw): Elo 1000 (trial 0) and 1020
(trial 3), against 1110 / 956 for the previous unshaped 6,000-node
version — the same strength within trial noise, with the clock risk
removed.

## Run it

```sh
MAKEFUN_ENV_URL=<the trial environment URL> python3 main.py
```

The engine plays a full trial against the environment named by
`MAKEFUN_ENV_URL`: it asks for the current game, answers every
"your_move" with the move its search chooses, and reports the outcome.

---

<sub>Entered on [make.fun](https://make.fun/?ref=bnx8bqjv&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
