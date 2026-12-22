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
| `solve <word>` | Attempt to solve the full word at once (wrong costs 1 life) |
| `hint` or `?` | Hint: first a persistent clue on the board, then a revealed letter |
| `new` or `skip` | Skip to a fresh word |
| `category <name\|any>` | Change category for the next round (`category` lists all) |
| `difficulty <level>` | Change difficulty (`easy`, `medium`, `hard`) |
| `stats` | Show all-time local stats |
| `help` | Show in-game command list |
| `quit`, `exit`, or `:q` | Stop and show your score |
| Ctrl+C / Ctrl+D | Stop cleanly |

Repeated and invalid guesses cost nothing. The board displays an A–Z keyboard
strip and a visual lives meter, with optional ANSI colours (automatically off
on non-TTYs, `NO_COLOR`, `TERM=dumb`, or `--no-colour`).

## Categories (265+ words)

`animals`, `food`, `general`, `nature`, `places`, `school`, `science`, `space`,
and `sports` — or `any` (the default) to mix them. All lists are offline and
kid-safe, every word has a clue, and recent words are never repeated back to
back. List them with `--list-categories`.

## Difficulty

| Difficulty | Words | Lives |
| --- | --- | --- |
| `easy` | Short (up to 5 letters) | 8 |
| `medium` | 5–7 letters | 6 |
| `hard` | Long (7+ letters) | 5 |

## Two-player mode

Run `omarchy-hangman --two-player` for pass-and-play: Player 1 types a secret
word (hidden with `getpass`) and an optional clue, then hands the keyboard to
Player 2.

## Scoring & local stats

A win earns 100 points, plus 10 per life left, plus a difficulty bonus
(medium +25, hard +50), minus 5 per wrong guess and 15 per hint, with a
minimum of 10. A loss earns nothing and resets your streak. Hints never cost a
life.

All-time stats (games played, win rate, total score, best round, best streak,
and wins by category) are saved locally in
`~/.local/share/omarchy-hangman/stats.json`. View them with `--stats` or
disable saving with `--no-save`.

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
