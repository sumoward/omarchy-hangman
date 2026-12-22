# Omarchy Hangman

Terminal Hangman for Omarchy: offline, kid-safe categories, difficulty
levels, ASCII gallows, hints, and a score/streak across rounds. Python
standard library only — no dependencies, no network.

## Quick start

```bash
git clone https://github.com/sumoward/omarchy-hangman.git
cd omarchy-hangman
python3 -m omarchy_hangman
```

Or, as an Omarchy plugin, use the bar tile / launcher:

```bash
./scripts/launch.sh --category animals --difficulty easy
```

## Pages

- [Playing](Playing.md) — rules, controls, categories, difficulty, scoring.
- [Development](Development.md) — layout, tests, demo/selftest, adding words.

## Verify an install (headless)

```bash
python3 -m omarchy_hangman --selftest   # selftest: PASS
python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy
```

Licence: MIT, Copyright (c) 2026 Brian Ward.
