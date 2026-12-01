# Tiny Checkers Engine — 4 KB of Python

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/emasinves0-commits/tiny-checkers-engine-4kb/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/emasinves0-commits/tiny-checkers-engine-4kb/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

A checkers engine (8x8 English draughts, OpenSpiel rules) in 2,904 bytes of
Python 3.13 standard library — entry for the make.fun bounty
[The strongest checkers engine in 4 KB of Python](https://make.fun/bounty/tiny-checkers-01-run-20261201).

## How it plays

- **Bitboards** (32 dark squares in three 32-bit masks) with precomputed
  step/jump geometry; compulsory captures, multi-jumps, crowning ends the
  move — move generation verified 82/82 positions against the contest env.
- **Iterative-deepening PVS alpha-beta** to a fixed 6,000-node budget per
  move (deterministic: same position, same move — no clock, no randomness),
  with capture quiescence past the depth limit, a transposition table,
  killer moves and a history table.
- **Evaluation** (from the side to move): man 100 / king 130, piece-square
  terms (advance, centre, back-rank guard, king centralisation) and a
  trade term that rewards the side ahead in material more as pieces leave.
- The 40-ply no-capture draw and the 400-ply cap are honoured in search.

## Local results (practice trials vs the house ladder, kit env)

| trial | Elo | W–D–L | think (of 360 s) |
|-------|-----|-------|------------------|
| 0 (8k nodes) | 1208 | 4–15–5 | 270 s |
| 1 (8k nodes) | 1222 | 6–15–3 | 198 s |
| 2 (8k nodes) | 1086 | 4–9–11 | 360 s — clock exhausted, last 4 games lost on time |
| 2 (6k nodes) | 1159 | 6–9–9 | 255 s |

Mean Elo ≈ 1215 over trials 0–1 (8,000-node version); the submitted
6,000-node version trades a little depth for a safe clock margin — the
8,000-node trial on trial-2 burned the whole 360 s clock on a slow CPU and
lost its last 4 games on time (Elo 1086), while 6,000 nodes finished the
same instance at 1159 with 105 s to spare.

## Layout

- `main.py` — the whole engine (zlib-packed source, 2,904 bytes ≤ 4,096).
  It talks to the contest env at `MAKEFUN_ENV_URL` only and makes no model
  calls. The readable source is kept with the build notes, outside this
  repo (the entry-size rule allows only the entrypoint here).
- `LICENSE` — MIT.

The evaluation follows the design published in the contest kit's house
engine (material + piece-square + trade term); all code here is original.
