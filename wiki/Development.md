# Development

Python 3.10+, standard library only. There is nothing to install to work
on the game.

## Layout

```text
omarchy_hangman/
  __init__.py    version
  __main__.py    python3 -m omarchy_hangman
  words.py       offline kid-safe word lists, categories, difficulty bands
  game.py        pure rules: HangmanGame, Session, ASCII gallows (no I/O)
  cli.py         argparse, interactive loop, --demo, --selftest
tests/
  test_game.py   rules, gallows, scoring, word lists
  test_cli.py    demo determinism, selftest, parser
scripts/launch.sh  open the game in a terminal (Omarchy launcher)
manifest.json      Omarchy plugin declaration (io.github.sumoward.hangman)
BarWidget.qml      bar launcher tile stub
wiki/              these pages (mirrored to the GitHub wiki)
```

Keep rules in `game.py` free of I/O so they stay unit-testable; terminal
handling belongs in `cli.py`.

## Test and verify

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile omarchy_hangman/*.py tests/*.py
python3 -m omarchy_hangman --selftest
python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy
```

CI (`.github/workflows/ci.yml`) runs the same checks on Python 3.10–3.13.

## Adding words or a category

Edit `WORD_LISTS` in `omarchy_hangman/words.py`: `(WORD, "hint")` pairs,
A–Z only, kid-safe, no duplicates within a category, and a spread of
lengths so easy/medium/hard all have words. Tests enforce the shape.
A new category key automatically appears in `--category` choices and
`--list-categories`.

## Releasing

1. Update `version` in `pyproject.toml`, `manifest.json`, and
   `omarchy_hangman/__init__.py`.
2. Move the `CHANGELOG.md` "Unreleased" notes into a dated release.
3. Tag `vX.Y.Z` and publish.
