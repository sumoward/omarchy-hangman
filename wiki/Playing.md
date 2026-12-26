# Playing Omarchy Hangman

## The idea

The game picks a secret word. Guess one letter at a time — or solve the whole
word at once. Right letters reveal everywhere they appear; wrong guesses draw
another part of the ASCII gallows and cost a life. Reveal the whole word before
your lives run out.

## Controls

Every single letter `a`–`z` (including `h` and `q`) always guesses that letter.

| Input | Action |
| --- | --- |
| `a`–`z` + Enter | Guess that letter (case does not matter) |
| `solve <word>` | Attempt to solve the full word at once (wrong costs 1 life); a bare word must match the secret's length |
| `hint` or `?` | Show the clue on the board, then reveal letters (start with a letter if there's no clue) |
| `new` or `skip` | Skip to a fresh word |
| `category <name\|any>` | Change category for the next round (`category` lists all; not used in two-player mode) |
| `difficulty <level>` | Change difficulty for the next round (`easy`, `medium`, `hard`) |
| `stats` | Show all-time local stats |
| `help` | Show in-game command list |
| `quit`, `exit`, or `:q` | Stop and show your score |
| Ctrl+C / Ctrl+D | Stop cleanly |

Letter and word guesses accept ASCII letters only. Repeated and invalid guesses
cost nothing. The board displays an A–Z keyboard
strip and a visual lives meter, with optional ANSI colours. Colour is off by
default on non-TTYs, with `NO_COLOR` or `TERM=dumb`. `--colour` overrides
those defaults but not `--no-colour`.

## Categories (271 entries, 260 distinct words)

`animals`, `food`, `general`, `nature`, `places`, `school`, `science`, `space`,
and `sports` — nine offline, kid-safe lists, each word with a clue. Choose
`any` (the default) to mix them. The game avoids recent words when possible
and won't repeat the last word if there's an alternative. List the categories
with `--list-categories`.

## Difficulty

| Difficulty | Words | Lives |
| --- | --- | --- |
| `easy` | Short (up to 5 letters) | 8 |
| `medium` | 5–7 letters | 6 |
| `hard` | Long (7+ letters) | 5 |

## Two-player mode

Run `omarchy-hangman --two-player` for pass-and-play: Player 1 types a secret
word of at least two A–Z letters and an optional clue, then hands the keyboard
to Player 2. If the terminal can't hide secret input, the game exits without
echoing the secret. The clue is sanitized before display to remove terminal
escapes and other non-printable characters. Finished rounds count toward the
session score and streak only, not lifetime stats.

## Scoring & local stats

A win earns 100 points, plus 10 per life left, plus a difficulty bonus
(medium +25, hard +50), minus 5 per wrong guess and 15 per hint, with a
minimum of 10. A loss earns nothing and resets your streak. Hints never cost a
life.

All-time stats (games played, win rate, total score, best round, best streak,
and wins by category) are saved locally in
`$XDG_DATA_HOME/omarchy-hangman/stats.json`, or
`~/.local/share/omarchy-hangman/stats.json` if `XDG_DATA_HOME` is unset or
empty. View them with `--stats` or in-game `stats`. Use `--no-save` to play
without reading or writing the file; explicit `--stats` still reads it.

## Options

```bash
omarchy-hangman --category science --difficulty hard
omarchy-hangman --two-player               # pass-and-play mode
omarchy-hangman --seed 42                  # reproducible word sequence
omarchy-hangman --stats                    # show lifetime local stats
omarchy-hangman --no-colour                # plain monochrome output
omarchy-hangman --demo                     # watch a scripted game (no input)
omarchy-hangman --selftest                 # check the install
```
