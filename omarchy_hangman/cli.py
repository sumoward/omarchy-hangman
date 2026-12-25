"""Command-line interface for Omarchy Hangman (stdlib only, offline)."""

from __future__ import annotations

import argparse
import getpass
import random
import re
import sys
import warnings
from pathlib import Path

from . import __version__
from .game import HangmanGame, LifetimeStats, Session, should_colour
from .words import DIFFICULTIES, categories, choose_word

# Rough English letter frequency, used by the non-interactive demo.
DEMO_ORDER = "ETAOINSHRDLUCMFWYPVBGKJQXZ"
_ANSI_ESCAPE = re.compile(
    r"(?:\x1b[\]PX^_]|\x90|\x98|[\x9d-\x9f])[^\x07\x1b\x9c]*(?:\x07|\x1b\\|\x9c|$)"
    r"|(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]"
    r"|\x1b[ -/]*[0-~]"
)

INTERACTIVE_HELP = """Commands:
  a-z                   Guess that letter (including 'h' and 'q'!)
  solve <word>          Try to solve the entire word at once (wrong costs 1 life)
  hint  (or ?)          Take a hint (clue first, then a revealed letter)
  new   (or skip)       Start a fresh word
  category <name|any>   Switch word category (or 'category' to list all)
  difficulty <level>    Switch difficulty: easy, medium, hard
  stats                 Show all-time local stats
  help                  Show this help
  quit  (or exit, :q)   Stop and show your score"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="omarchy-hangman",
        description="Terminal Hangman for Omarchy. Offline, kid-safe word "
        "lists, ASCII gallows, hints, full-word solve, 2-player mode, score and streaks.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--category", choices=[*categories(), "any"], default="any",
                   help="word category (default: any)")
    p.add_argument("--difficulty", choices=DIFFICULTIES, default="medium",
                   help="easy: short words, 8 lives; medium: 6; hard: long words, 5")
    p.add_argument("--seed", type=int, default=None,
                   help="seed for reproducible word choice")
    p.add_argument("--two-player", action="store_true",
                   help="pass-and-play mode: player 1 enters a secret word secretly")
    p.add_argument("--stats", action="store_true",
                   help="print all-time local stats and exit")
    p.add_argument("--no-save", action="store_true",
                   help="do not save results to local stats file")
    p.add_argument("--no-colour", "--no-color", action="store_true",
                   dest="no_colour",
                   help="disable ANSI colour (also honoured: NO_COLOR, TERM=dumb)")
    p.add_argument("--colour", "--color", action="store_true",
                   dest="force_colour",
                   help="force ANSI colour even when not a TTY")
    p.add_argument("--demo", action="store_true",
                   help="non-interactive demo game (headless-safe), then exit")
    p.add_argument("--selftest", action="store_true",
                   help="run built-in checks, print PASS/FAIL, then exit")
    p.add_argument("--list-categories", action="store_true",
                   help="list categories and exit")
    return p


def _new_game(
    category_arg: str,
    difficulty: str,
    rng: random.Random,
    recent_words: list[str] | None = None,
) -> HangmanGame:
    category = None if category_arg == "any" else category_arg
    word, hint, chosen = choose_word(category, difficulty, rng, exclude=recent_words)
    return HangmanGame(
        word=word, category=chosen, hint_text=hint, difficulty=difficulty
    )


def _prompt_two_player_game(difficulty: str) -> HangmanGame | None:
    """Prompt Player 1 for a hidden secret word and optional clue."""
    print("Two-player mode: Player 1, enter a secret word (input is hidden).")
    while True:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                secret = getpass.getpass("Secret word (letters A-Z only, blank to quit): ").strip()
        except getpass.GetPassWarning:
            print("Hidden input is unavailable: cannot disable terminal echo.", file=sys.stderr)
            return None
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if not secret:
            return None
        if len(secret) < 2 or not secret.isalpha() or not secret.isascii():
            print("Please use at least 2 letters A-Z with no spaces or numbers.")
            continue
        try:
            clue = input("Optional clue for Player 2 (press Enter to skip): ")
            clue = "".join(filter(str.isprintable, _ANSI_ESCAPE.sub("", clue))).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        return HangmanGame(
            word=secret,
            category="two-player",
            hint_text=clue,
            difficulty=difficulty,
        )


def run_demo(args: argparse.Namespace) -> int:
    """Play one scripted game. Deterministic for a given --seed."""
    rng = random.Random(42 if args.seed is None else args.seed)
    game = _new_game(args.category, args.difficulty, rng)
    session = Session()
    colour = should_colour(
        no_colour=getattr(args, "no_colour", False),
        force_colour=getattr(args, "force_colour", False),
    )
    print(f"Omarchy Hangman demo (seed={42 if args.seed is None else args.seed}, "
          f"category={game.category}, difficulty={game.difficulty})")
    print(game.board(colour=colour))
    for letter in DEMO_ORDER:
        if game.is_over:
            break
        result = game.guess(letter)
        print(f"Guess {letter}: {result}   {game.masked}   lives={game.remaining}")
    print(game.board(colour=colour))
    points = session.record(game)
    outcome = "won" if game.is_won else "lost"
    print(f"Demo {outcome}: the word was {game.word} (+{points} points). "
          f"{session.summary()}")
    return 0


def run_selftest() -> int:
    """Small built-in checks so a headless install can verify itself."""
    def check(condition: bool, description: str) -> None:
        if not condition:
            raise AssertionError(description)

    try:
        game = HangmanGame(word="QUEEN", category="general", difficulty="easy",
                           hint_text="A monarch on a chessboard")
        check(game.masked == "_ _ _ _ _", "initial word mask")
        check(game.guess("q") == "correct", "lowercase letter guess")
        check(game.guess("Q") == "repeat", "repeated letter guess")
        check(game.guess("z") == "wrong", "wrong letter guess")
        check(game.guess("1") == "invalid", "invalid letter guess")
        check("Hint:" in game.use_hint(), "hint text")
        check(game.guess_word("QUEEN") == "won" and game.score() > 0, "winning solve and score")
        loser = HangmanGame(word="DOG", difficulty="hard")
        for letter in "BCFHJ":
            loser.guess(letter)
        check(loser.is_lost and loser.score() == 0, "loss and score")
        for category in categories():
            word, hint, chosen = choose_word(category, "medium", random.Random(1))
            check(bool(word.isalpha() and hint and chosen == category), f"word pool: {category}")
        session = Session()
        session.record(game)
        check(session.streak == 1 and session.score > 0, "session streak and score")
    except AssertionError as exc:
        print(f"selftest: FAIL ({exc})")
        return 1
    print("selftest: PASS")
    return 0


def play_interactive(
    args: argparse.Namespace,
    stats_path: Path | None = None,
) -> int:
    rng = random.Random(args.seed)
    session = Session()
    stats = LifetimeStats.load(stats_path) if not args.no_save else LifetimeStats()
    colour = should_colour(
        no_colour=args.no_colour, force_colour=args.force_colour
    )
    current_category = args.category
    current_difficulty = args.difficulty
    recent_words: list[str] = []

    print("Omarchy Hangman — guess the word, one letter at a time.")
    print("Type a letter (a-z), 'solve <word>', 'hint' (?), 'help', or 'quit'.\n")

    while True:
        if args.two_player:
            game = _prompt_two_player_game(current_difficulty)
            if game is None:
                print("Goodbye!")
                print(session.summary())
                return 0
            print("\nHand the keyboard to Player 2!\n")
        else:
            game = _new_game(current_category, current_difficulty, rng, recent_words)
            recent_words.append(game.word)
            recent_words = recent_words[-15:]

        skipped = False
        while not game.is_over:
            print(game.board(colour=colour, show_keyboard=True))
            try:
                raw = input("\nYour guess: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                print(session.summary())
                return 0

            low = raw.lower()
            if not low:
                continue
            if low in ("quit", "exit", ":q"):
                print("Goodbye!")
                print(session.summary())
                return 0
            if low == "help":
                print(INTERACTIVE_HELP)
                continue
            if low == "stats":
                print(stats.format_report())
                continue
            if low in ("new", "skip"):
                print(f"Skipped round. The word was {game.word}.\n")
                skipped = True
                break
            if low in ("hint", "?"):
                print(game.use_hint())
                continue
            if low == "category" or low.startswith("category "):
                if args.two_player:
                    print("Categories are not used in two-player mode.")
                    continue
                target = low.partition(" ")[2].strip()
                valid = (*categories(), "any")
                if not target:
                    print("Categories: " + ", ".join(valid))
                elif target in valid:
                    current_category = target
                    print(f"Category set to '{current_category}' (applies next round).")
                else:
                    print(f"Unknown category '{target}'. Choose from: {', '.join(valid)}")
                continue
            if low == "difficulty" or low.startswith("difficulty "):
                target = low.partition(" ")[2].strip()
                if not target:
                    print("Difficulties: " + ", ".join(DIFFICULTIES))
                elif target in DIFFICULTIES:
                    current_difficulty = target
                    print(f"Difficulty set to '{current_difficulty}' (applies next round).")
                else:
                    print(f"Unknown difficulty '{target}'. Choose from: {', '.join(DIFFICULTIES)}")
                continue
            if low == "solve" or low.startswith("solve "):
                attempt = low.partition(" ")[2].strip()
                result = game.guess_word(attempt)
                if result == "wrong":
                    print(f"Not '{attempt.upper()}' — that costs a life.")
                elif result == "repeat":
                    print("You already tried that word.")
                elif result == "invalid":
                    print("Usage: solve <word> (letters A-Z only).")
                continue

            # Single letter A-Z ALWAYS guesses the letter (including 'h' and 'q'!).
            if len(low) == 1 and low.isalpha() and low.isascii():
                result = game.guess(low)
                messages = {
                    "correct": f"Yes! '{low.upper()}' is in the word.",
                    "wrong": f"No, '{low.upper()}' is not in the word.",
                    "repeat": f"You already guessed '{low.upper()}'.",
                    "invalid": "Please type a single letter A-Z, 'hint', 'solve <word>', or 'quit'.",
                }
                if result in messages:
                    print(messages[result])
                continue

            # Typing a multi-letter alphabetic word matching word length acts as a solve attempt.
            if low.isalpha() and low.isascii() and len(low) == len(game.word):
                result = game.guess_word(low)
                if result == "wrong":
                    print(f"Not '{low.upper()}' — that costs a life.")
                elif result == "repeat":
                    print("You already tried that word.")
                continue

            print("Please type a letter A-Z, 'solve <word>', 'hint' (?), 'help', or 'quit'.")

        if skipped:
            continue

        print(game.board(colour=colour, show_keyboard=True))
        points = session.record(game)
        if not args.no_save and not args.two_player:
            stats.record(game)
            if not stats.save(stats_path):
                print("Warning: could not save all-time stats.", file=sys.stderr)

        if game.is_won:
            print(f"\nYou won! The word was {game.word} (+{points} points).")
        else:
            print(f"\nOut of lives. The word was {game.word}.")
        if game.hint_text and not game.clue_shown:
            print(f"Clue was: {game.hint_text}")
        print(session.summary())

        try:
            again = input("\nPlay again? [Y/n] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if again in ("n", "no", "quit", "exit", ":q"):
            return 0
        print()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.list_categories:
        print("\n".join(categories()))
        return 0
    if args.stats:
        print(LifetimeStats.load().format_report())
        return 0
    if args.selftest:
        return run_selftest()
    if args.demo:
        return run_demo(args)
    return play_interactive(args)


if __name__ == "__main__":
    sys.exit(main())
