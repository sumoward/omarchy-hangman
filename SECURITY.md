# Security Policy

## Supported versions

The latest release on the `main` branch is supported. This is a small
offline game; fixes land on `main` and in the next release.

## Reporting a vulnerability

Please do not open a public issue for a security problem. Instead, use
GitHub's private vulnerability reporting for this repository
(Security → Report a vulnerability), or contact the maintainer privately.

Include: what you found, how to reproduce it, and the version or commit.
You should get an acknowledgement within a week.

## Scope and design notes

- The game is fully offline: it makes no network requests, reads no files
  outside its own package, and stores nothing between runs.
- It has no dependencies beyond the Python standard library.
- `scripts/launch.sh` passes its arguments through to the game; arguments
  are quoted (`%q`) before being handed to the terminal's shell.
- Word lists are data in `omarchy_hangman/words.py`; treat contributions
  to them as code in review.
