# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

- Print launcher help directly for `-h` as well as `--help`, without opening a terminal.
- Reject non-ASCII letter and word guesses without costing a life, even when
  their case conversion produces ASCII letters.
- Recover from malformed lifetime stats, save updates atomically, and warn
  when a save fails.
- Keep secret entry hidden in two-player mode, display clues as printable
  text, and enforce A–Z secret words.
- When every candidate word was played recently, still avoid the last word
  if there's an alternative. Explain bare `solve` and two-player
  `category` commands.
- Keep the built-in self-test active with Python optimization enabled.

### Changed

- Run tests with pytest in CI and add optimized self-test, launcher syntax,
  manifest JSON, and installed-wheel checks.

## [0.2.0] - 2026-12-22

### Fixed

- Fixed critical interactive input bug where typing `h` triggered a hint and `q`
  quit the game instead of guessing the letters H and Q.
- Fixed `scripts/launch.sh` empty argument quoting when invoked with no flags.
- Fixed gallows stage scaling so intermediate mistakes on easy (8 lives) never
  jump prematurely to the final losing frame.
- Fixed `BarWidget.qml` contrast and wired manifest `category`/`difficulty`
  settings through to `scripts/launch.sh`.

### Added

- Expanded word lists to 271 entries across nine categories (added `space`
  and `sports`) and added recent-word avoidance within a session.
- Visual A–Z keyboard strip, lives bar, persistent clue display on the board,
  and optional ANSI colours (respecting `NO_COLOR`, `TERM=dumb`, `--no-colour`).
- Full-word solve (`solve <word>` or typing a word of matching length).
- Two-player pass-and-play mode (`--two-player`) with hidden word entry.
- In-game `category`, `difficulty`, `new`/`skip`, `stats`, and `help` commands.
- Local offline all-time statistics (`~/.local/share/omarchy-hangman/stats.json`,
  `--stats`, `--no-save`).

## [0.1.0] - 2026-12-22

### Added

- Terminal Hangman for Omarchy, Python standard library only.
- Seven offline, kid-safe categories (`animals`, `food`, `nature`,
  `school`, `science`, `places`, `general`), every word with a hint.
- Difficulty levels: easy (short words, 8 lives), medium (6 lives),
  hard (long words, 5 lives).
- Seven-stage ASCII gallows, scaled to the lives available.
- Hints: a clue first, then a revealed letter; hints cost points, not lives.
- Score and win streak carried across rounds.
- `--seed`, `--category`, `--difficulty`, `--list-categories` options.
- Non-interactive `--demo` (scripted game) and `--selftest` modes for
  headless testing and install checks.
- Omarchy plugin `manifest.json` (`io.github.sumoward.hangman`, Games)
  with a bar-widget launcher stub and `scripts/launch.sh`.
- Unit tests, CI, wiki pages, and community health files.
