# Accessibility

Omarchy Hangman is a plain-text terminal game, designed to be playable
without sight of colour, animation, or fine timing.

## What is built in

- **No colour, ever.** Nothing is communicated by colour alone; correct,
  wrong, repeat, and invalid guesses each get a sentence in words.
- **Screen-reader friendly order.** Each turn prints the gallows, then
  category and difficulty, then the word as spaced letters/underscores
  with its length, then wrong guesses and lives left — a sensible
  top-to-bottom reading order.
- **No time pressure.** There is no timer. Take as long as you like
  between guesses.
- **Forgiving input.** Upper or lower case both work; repeated or invalid
  guesses cost nothing and are explained; `hint` and `quit` are words, not
  key chords. Ctrl+C and Ctrl+D exit cleanly with your score.
- **Hints without penalty to lives.** A hint costs points only, so asking
  for help never ends a game early.
- **Works in any terminal**, including over SSH and in a dumb terminal:
  output is ASCII only, no escape sequences, no cursor addressing.
- **Deterministic mode.** `--seed` lets a teacher or supporter reproduce
  exactly the game someone else is playing.

## Known limits

- The ASCII gallows is decorative; the same information (lives left, wrong
  guesses) is always also given in words. If the drawing is noise for your
  screen reader, lives/wrong-guess lines carry the game.
- Words are English, A–Z only; there is no support yet for accented
  letters or other languages.
- The bar widget (`BarWidget.qml`) is a launcher tile only; the game
  itself is played in the terminal.

## Feedback

Accessibility problems are bugs. Please open an issue describing your
setup (terminal, screen reader, font size) and what got in the way.
