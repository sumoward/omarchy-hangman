# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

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
