# Omarchy Hangman

Terminal Hangman for Omarchy: offline, kid-safe categories, difficulty
levels, ASCII gallows, visual A–Z keyboard, full-word solve, two-player
pass-and-play mode, hints, and persistent local stats/streaks. Python
standard library only — no dependencies, no network.

## Quick start

```bash
git clone https://github.com/sumoward/omarchy-hangman.git
cd omarchy-hangman
python3 -m omarchy_hangman
```

Or, as an Omarchy plugin, click the bar tile (`BarWidget.qml`) or run the launcher:

```bash
./scripts/launch.sh --category animals --difficulty easy
```

`./scripts/launch.sh -h` and `--help` print usage without opening a terminal.

## Pages

- [Playing](Playing.md) — rules, controls, 9 categories, full-word solve, 2-player mode, stats.
- [Development](Development.md) — layout, tests, demo/selftest, adding words.

## Verify an install (headless)

```bash
python3 -m omarchy_hangman --selftest   # selftest: PASS
python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy
```

Licence: MIT, Copyright (c) 2026 Brian Ward.
