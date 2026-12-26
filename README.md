# Omarchy Hangman

[![CI](https://github.com/sumoward/omarchy-hangman/actions/workflows/ci.yml/badge.svg)](https://github.com/sumoward/omarchy-hangman/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Omarchy plugin](https://img.shields.io/badge/Omarchy-plugin-6b4fbb.svg)](manifest.json)

Terminal Hangman for [Omarchy](https://omarchy.org/): offline, kid-safe word
lists, ASCII gallows, visual A–Z keyboard, full-word solve, two-player
pass-and-play mode, hints, and persistent local stats/streaks. Python standard
library only — no dependencies, no network, no accounts.

Part of the Omarchy Classic Games set: small, honest, terminal-first games
that work on the machine you already have.

## Features

- **Nine categories (271 entries, 260 distinct words)** — `animals`, `food`,
  `nature`, `school`, `science`, `places`, `space`, `sports`, and `general`,
  all offline and kid-safe, each word with a clue. The game avoids recent words
  when possible and won't repeat the last word if there's an alternative.
- **Difficulty** — easy (short words, 8 lives), medium (6 lives),
  hard (long words, 5 lives).
- **Visual A–Z keyboard & lives meter** — shows remaining, matched, and
  eliminated letters plus a visual lives bar alongside the 7-stage ASCII gallows.
- **Full-word solve** — type `solve <word>` or enter a word of the same length
  as the secret. A wrong guess costs one life.
- **Two-player pass-and-play (`--two-player`)** — Player 1 enters a secret word
  of at least two A–Z letters and an optional clue, then hands the keyboard to
  Player 2. If the terminal can't hide secret input, the game exits without
  echoing the secret. Clues are sanitized before display. Rounds count toward
  the session score only, not lifetime stats.
- **Hints** — first a persistent clue shown on the board, then a revealed
  letter. If there's no clue, the first hint reveals a letter. Hints cost
  points, never a life.
- **Persistent stats & streaks** — score, win rate, best round, best streak, and
  wins by category saved locally to `$XDG_DATA_HOME/omarchy-hangman/stats.json`
  (or `~/.local/share/omarchy-hangman/stats.json` if `XDG_DATA_HOME` is unset or
  empty). View with `--stats` or in-game `stats`. Use `--no-save` to play
  without reading or writing the file; explicit `--stats` still reads it.
- **Optional ANSI colour** — off by default on non-TTYs, with `NO_COLOR` or
  `TERM=dumb`. `--colour` overrides those defaults but not `--no-colour`.
- **Reproducible & headless-friendly** — `--seed`, `--demo`, and `--selftest`.

## Install and run

Requires Python 3.10 or newer. Nothing to install for a quick game:

```bash
git clone https://github.com/sumoward/omarchy-hangman.git
cd omarchy-hangman
python3 -m omarchy_hangman
```

Or install the `omarchy-hangman` command:

```bash
pip install .
omarchy-hangman --category animals --difficulty easy
```

### As an Omarchy plugin

`manifest.json` declares the plugin (`io.github.sumoward.hangman`, category
Games) with a bar-widget entry point (`BarWidget.qml`) that passes your
configured `category` and `difficulty` settings into `scripts/launch.sh`:

```bash
./scripts/launch.sh --category school --difficulty easy
```

`./scripts/launch.sh -h` (or `--help`) prints usage without opening a terminal.

## Controls and options

In game, every single letter `a`–`z` (including `h` and `q`) always guesses that
letter! Letter and word guesses accept ASCII letters only. Multi-letter commands:

| Input | Action |
| --- | --- |
| `a`–`z` | Guess that letter |
| `solve <word>` | Attempt to solve the full word at once |
| `hint` (or `?`) | Take a hint (clue first, then a revealed letter) |
| `new` (or `skip`) | Start a fresh word |
| `category <name\|any>` | Change category for the next round (not used in two-player mode) |
| `difficulty <easy\|medium\|hard>` | Change difficulty for the next round |
| `stats` | Show all-time local stats |
| `help` | Show command list |
| `quit` (or `exit`, `:q`) | Stop and show your score |
| Ctrl+C / Ctrl+D | Stop cleanly |

```text
omarchy-hangman [--category {animals,food,general,nature,places,school,science,space,sports,any}]
                [--difficulty {easy,medium,hard}] [--seed N]
                [--two-player] [--stats] [--no-save]
                [--no-colour | --colour]
                [--demo] [--selftest] [--list-categories] [--version]
```

## Accessibility

Every state change is spelled out in plain text ("Yes! 'A' is in the word.",
"Lives left: 4") and never conveyed by colour alone. With colour off, output
is plain text: the gallows and keyboard use ASCII, but some messages contain
Unicode punctuation. See [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Development

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile omarchy_hangman/*.py
python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy
```

See the [wiki](wiki/Home.md), [CONTRIBUTING.md](CONTRIBUTING.md), and
[CHANGELOG.md](CHANGELOG.md).

## Licence

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Brian Ward.


## Install and remove

These commands require an Omarchy build with shell plugin support
(`omarchy plugin`). On other systems, use the terminal instructions above.

```sh
omarchy plugin add https://github.com/sumoward/omarchy-hangman.git --enable
omarchy plugin remove io.github.sumoward.hangman
```
