# Contributing to Omarchy Hangman

Thanks for helping. This is a small, dependency-free terminal game; keep it
that way and most contributions are easy to accept.

## Ground rules

- Python standard library only. No new runtime dependencies, no network
  calls, no telemetry.
- Words stay kid-safe, A–Z only, each with a short hint, in
  `omarchy_hangman/words.py`.
- Plain-text output: no colour-only meaning, no animation (see
  [ACCESSIBILITY.md](ACCESSIBILITY.md)).
- Be civil — see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Development setup

```bash
git clone https://github.com/sumoward/omarchy-hangman.git
cd omarchy-hangman
python3 -m omarchy_hangman --selftest
```

Python 3.10+ is all you need; there is nothing to install for development.

## Before you open a pull request

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile omarchy_hangman/*.py tests/*.py
python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy
```

- Add or update tests for any behaviour change (`tests/test_*.py`,
  `unittest` style).
- Note user-visible changes in [CHANGELOG.md](CHANGELOG.md) under
  "Unreleased".
- Keep the game logic in `game.py` free of I/O so it stays unit-testable;
  terminal handling belongs in `cli.py`.

## Reporting bugs and ideas

Use the issue templates. For a bug, the exact command (including `--seed`,
`--category`, and `--difficulty` if you used them) makes it reproducible.
