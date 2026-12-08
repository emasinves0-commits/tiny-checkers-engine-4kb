# Tiny Checkers Engine — 4 KB of Python (v4 revision)

Checkers engine (8x8 English draughts, OpenSpiel rules) for the make.fun
bounty "The strongest checkers engine in 4 KB of Python".

- Bitboards (32 dark squares, three 32-bit masks), compulsory captures,
  multi-jumps, crowning ends the move; 40-ply no-capture draw and the
  400-ply cap honoured in search.
- Iterative-deepening PVS alpha-beta with capture quiescence, transposition
  table, killers and history; deterministic node budgets (no clock reads).
- Evaluation: material (man 100 / king 119), piece-square terms (advance,
  centre, back-rank guard, king centralisation), a trade term, and a
  king-endgame corner-driving term.
- Revision v4: node budget recalibrated to the trial clock (15 s/game,
  360 s/trial) — total budget 5.5M nodes with per-move caps, so the engine
  keeps its depth without flag-falling on slow CPUs.
- Opening book for White's first replies after the three-move ballot.

main.py is a packed (lzma) build of the readable source; 4,091 bytes.
