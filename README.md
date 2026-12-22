# Omarchy Hangman

[![CI](https://github.com/sumoward/omarchy-hangman/actions/workflows/ci.yml/badge.svg)](https://github.com/sumoward/omarchy-hangman/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Omarchy plugin](https://img.shields.io/badge/Omarchy-plugin-6b4fbb.svg)](manifest.json)

Terminal Hangman for [Omarchy](https://omarchy.org/): offline, kid-safe word
lists, ASCII gallows, hints, and a score/streak that carries across rounds.
Python standard library only — no dependencies, no network, no accounts.

Part of the Omarchy Classic Games set: small, honest, terminal-first games
that work on the machine you already have.

## Demo

```text
$ python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy
Omarchy Hangman demo (seed=10, category=animals, difficulty=easy)
  +---+
  |   |
      |
      |
      |
      |
=========
Category: animals   Difficulty: easy
Word (5 letters): _ _ _ _ _
Wrong guesses: none   Lives left: 8
Guess E: wrong   _ _ _ _ _   lives=7
Guess T: wrong   _ _ _ _ _   lives=6
Guess A: correct   _ _ A _ _   lives=6
Guess O: wrong   _ _ A _ _   lives=5
Guess I: correct   _ _ A I _   lives=5
Guess N: correct   _ N A I _   lives=5
Guess S: correct   S N A I _   lives=5
Guess H: wrong   S N A I _   lives=4
Guess R: wrong   S N A I _   lives=3
Guess D: wrong   S N A I _   lives=2
Guess L: won   S N A I L   lives=2
  +---+
  |   |
  O   |
 /|\
      |
      |
=========
Category: animals   Difficulty: easy
Word (5 letters): S N A I L
Wrong guesses: E, T, O, H, R, D   Lives left: 2
Demo won: the word was SNAIL (+90 points). Score: 90   Streak: 1 (best 1)   Won 1/1
```

## Features

- **Categories** — `animals`, `food`, `nature`, `school`, `science`,
  `places`, and `general`, all offline and kid-safe, each word with a hint.
- **Difficulty** — easy (short words, 8 lives), medium (6 lives),
  hard (long words, 5 lives).
- **ASCII gallows** — seven stages, scaled to your lives.
- **Hints** — first a clue, then a revealed letter. Hints cost points,
  never a life.
- **Score and streak** — points for wins (more on harder levels, fewer
  after wrong guesses and hints), with a running streak across rounds.
- **Reproducible** — `--seed` makes word choice deterministic, handy for
  classrooms, tests, and sharing a puzzle.
- **Headless-friendly** — `--demo` plays a scripted game and `--selftest`
  verifies the install, both without a terminal.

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
Games) with a bar-widget entry point (`BarWidget.qml`, a launcher tile).
The game itself is the terminal program; `scripts/launch.sh` opens it in
your terminal (`$TERMINAL`, alacritty, kitty, foot, wezterm,
gnome-terminal, or xterm), or plays in place if you are already in one:

```bash
./scripts/launch.sh --category school --difficulty easy
```

## Controls and options

In game, type one letter and press Enter. Also:

| Input | Action |
| --- | --- |
| `a`–`z` | Guess that letter |
| `hint` (or `?`) | Take a hint (clue first, then a revealed letter) |
| `quit` (or `q`) | Stop and show your score |
| Ctrl+C / Ctrl+D | Stop cleanly |

```text
omarchy-hangman [--category {animals,food,general,nature,places,school,science,any}]
                [--difficulty {easy,medium,hard}] [--seed N]
                [--demo] [--selftest] [--list-categories] [--version]
```

Examples:

```bash
omarchy-hangman --category science --difficulty hard
omarchy-hangman --seed 42                  # same word sequence every time
omarchy-hangman --demo --seed 10 --category animals --difficulty easy
omarchy-hangman --selftest                 # prints: selftest: PASS
omarchy-hangman --list-categories
```

## Accessibility

Plain text only: no colour, no animation, no timing pressure, and every
state change is spelled out in words ("Yes! That letter is in the word",
"Lives left: 4") rather than shown by colour alone. The board reads
sensibly top-to-bottom in a screen reader. See
[ACCESSIBILITY.md](ACCESSIBILITY.md) for details and known limits.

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
