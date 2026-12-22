# Playing Omarchy Hangman

## The idea

The game picks a secret word. Guess one letter at a time: right letters are
revealed everywhere they appear; wrong letters draw another part of the
ASCII gallows and cost a life. Reveal the whole word before your lives run
out.

## Controls

| Input | Action |
| --- | --- |
| `a`–`z` + Enter | Guess that letter (case does not matter) |
| `hint` or `?` | Hint: first a clue, then a revealed letter |
| `quit` or `q` | Stop and show your score |
| Ctrl+C / Ctrl+D | Stop cleanly |

Repeated and invalid guesses cost nothing. After each round you are asked
whether to play again; your score and streak carry over.

## Categories

`animals`, `food`, `nature`, `school`, `science`, `places`, `general` —
or `any` (the default) to mix them. All lists are offline and kid-safe,
and every word has a hint. List them with `--list-categories`.

## Difficulty

| Difficulty | Words | Lives |
| --- | --- | --- |
| `easy` | Short (up to 5 letters) | 8 |
| `medium` | 5–7 letters | 6 |
| `hard` | Long (7+ letters) | 5 |

## Scoring

A win earns 100 points, plus 10 per life left, plus a difficulty bonus
(medium +25, hard +50), minus 5 per wrong guess and 15 per hint, with a
minimum of 10. A loss earns nothing and resets your streak. Hints never
cost a life.

## Options

```bash
omarchy-hangman --category science --difficulty hard
omarchy-hangman --seed 42        # reproducible word sequence
omarchy-hangman --demo           # watch a scripted game (no input needed)
omarchy-hangman --selftest       # check the install
```

`--seed` is handy in a classroom: everyone who uses the same seed,
category, and difficulty gets the same words in the same order.
