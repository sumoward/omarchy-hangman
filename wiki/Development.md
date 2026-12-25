# Development

Python 3.10+, standard library only. There is nothing to install to work
on the game.

## Layout

```text
omarchy_hangman/
  __init__.py    version (0.2.0)
  __main__.py    python3 -m omarchy_hangman
  words.py       9 offline kid-safe categories (271 entries), difficulty bands, repeat avoidance
  game.py        pure rules: HangmanGame, Session, LifetimeStats, ANSI colour policy, keyboard strip
  cli.py         argparse, interactive loop, 2-player mode, --demo, --selftest, --stats
tests/
  test_game.py   rules, full-word solve, gallows, colour policy, stats, word lists
  test_cli.py    demo determinism, selftest, parser, H/Q & solve regression tests
  test_launcher.py  launcher argument forwarding
scripts/launch.sh  open the game in a terminal (Omarchy launcher)
manifest.json      Omarchy plugin declaration (io.github.sumoward.hangman)
BarWidget.qml      bar launcher tile passing category/difficulty settings
wiki/              these pages (mirrored to the GitHub wiki)
```

Keep rules in `game.py` free of terminal I/O so they stay unit-testable; CLI
interaction belongs in `cli.py`.

## Test and verify

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile omarchy_hangman/*.py tests/*.py
python3 -m omarchy_hangman --selftest
python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy
```

CI (`.github/workflows/ci.yml`) runs pytest, Python compilation, normal and
optimized self-tests, launcher shell syntax and manifest JSON validation, and
an installed-wheel smoke test on Python 3.10–3.13. The `unittest` discovery
and standalone demo commands above are for local verification.

## Adding words or a category

Edit `WORD_LISTS` in `omarchy_hangman/words.py`: `(WORD, "hint")` pairs,
A–Z only, kid-safe, no duplicates within a category, and a spread of
lengths so easy/medium/hard all have words. Tests check the entry format and
reject duplicates within a category.
A new category key automatically appears in `--category` choices and
`--list-categories`.

## Releasing

1. Update `version` in `pyproject.toml`, `manifest.json`, and
   `omarchy_hangman/__init__.py`.
2. Update `CHANGELOG.md` and `wiki/`.
3. Tag `vX.Y.Z` and publish.
