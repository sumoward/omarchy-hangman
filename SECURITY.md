# Security Policy

## Supported versions

The latest release is supported. Fixes land on `master` and in the next release.

## Reporting a vulnerability

Please do not open a public issue for a security problem. Instead, use
GitHub's private vulnerability reporting for this repository
(Security → Report a vulnerability), or contact the maintainer privately.

Include: what you found, how to reproduce it, and the version or commit.
You should get an acknowledgement within a week.

## Scope and design notes

- The game makes no network requests. It stores only lifetime game
  statistics locally, in `$XDG_DATA_HOME/omarchy-hangman/stats.json` or
  `~/.local/share/omarchy-hangman/stats.json` if `XDG_DATA_HOME` is unset
  or empty. Use `--no-save` to play without reading or writing that file;
  the explicit `--stats` command reads it. Two-player rounds do not save
  results, secret words, or clues.
- It has no dependencies beyond the Python standard library.
- `scripts/launch.sh` passes its arguments through to the game; arguments
  are quoted (`%q`) before being handed to the terminal's shell.
- Word lists are data in `omarchy_hangman/words.py`; treat contributions
  to them as code in review.
