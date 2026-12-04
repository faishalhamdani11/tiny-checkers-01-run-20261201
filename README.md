# Tiny Checkers Engine — make.fun bounty entry

[![make.fun bounty](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/faishalhamdani11/tiny-checkers-01-run-20261201/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/faishalhamdani11/tiny-checkers-01-run-20261201/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

Bounty: https://make.fun/bounty/tiny-checkers-01-run-20261201

A checkers engine (8x8 English draughts, OpenSpiel dialect) in under
4 KB of Python 3.13, standard library only. `main.py` alone is the
engine: it plays the gauntlet through the env at `MAKEFUN_ENV_URL`.

The search is negamax alpha-beta with iterative deepening to a fixed
node budget (never a clock, so replays match), a transposition table,
capture quiescence (captures are compulsory, so the search extends
through them), and an evaluation of material (man 100, king 175),
advancement, back-rank guard, king centralisation, and a trade-down
term that makes a material lead count for more as pieces come off.

Run it against a local env:

    MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 main.py
