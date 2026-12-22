"""Command-line interface for Omarchy Hangman (stdlib only, offline)."""

from __future__ import annotations

import argparse
import random
import sys

from . import __version__
from .game import HangmanGame, Session
from .words import DIFFICULTIES, categories, choose_word

# Rough English letter frequency, used by the non-interactive demo.
DEMO_ORDER = "ETAOINSHRDLUCMFWYPVBGKJQXZ"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="omarchy-hangman",
        description="Terminal Hangman for Omarchy. Offline, kid-safe word "
        "lists, ASCII gallows, hints, score and streaks.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--category", choices=[*categories(), "any"], default="any",
                   help="word category (default: any)")
    p.add_argument("--difficulty", choices=DIFFICULTIES, default="medium",
                   help="easy: short words, 8 lives; medium: 6; hard: long words, 5")
    p.add_argument("--seed", type=int, default=None,
                   help="seed for reproducible word choice")
    p.add_argument("--demo", action="store_true",
                   help="non-interactive demo game (headless-safe), then exit")
    p.add_argument("--selftest", action="store_true",
                   help="run built-in checks, print PASS/FAIL, then exit")
    p.add_argument("--list-categories", action="store_true",
                   help="list categories and exit")
    return p


def _new_game(args: argparse.Namespace, rng: random.Random) -> HangmanGame:
    category = None if args.category == "any" else args.category
    word, hint, chosen = choose_word(category, args.difficulty, rng)
    return HangmanGame(word=word, category=chosen, hint_text=hint,
                       difficulty=args.difficulty)


def run_demo(args: argparse.Namespace) -> int:
    """Play one scripted game. Deterministic for a given --seed."""
    rng = random.Random(42 if args.seed is None else args.seed)
    game = _new_game(args, rng)
    session = Session()
    print(f"Omarchy Hangman demo (seed={42 if args.seed is None else args.seed}, "
          f"category={game.category}, difficulty={game.difficulty})")
    print(game.board())
    for letter in DEMO_ORDER:
        if game.is_over:
            break
        result = game.guess(letter)
        print(f"Guess {letter}: {result}   {game.masked}   lives={game.remaining}")
    print(game.board())
    points = session.record(game)
    outcome = "won" if game.is_won else "lost"
    print(f"Demo {outcome}: the word was {game.word} (+{points} points). "
          f"{session.summary()}")
    return 0


def run_selftest() -> int:
    """Small built-in checks so a headless install can verify itself."""
    try:
        game = HangmanGame(word="CAT", category="animals", difficulty="easy",
                           hint_text="A small pet that purrs")
        assert game.masked == "_ _ _"
        assert game.guess("c") == "correct"
        assert game.guess("C") == "repeat"
        assert game.guess("Z") == "wrong"
        assert game.guess("1") == "invalid"
        assert "Hint:" in game.use_hint()
        assert game.guess("A") == "correct"
        assert game.guess("T") == "won" and game.score() > 0
        loser = HangmanGame(word="DOG", difficulty="hard")
        for letter in "BCFHJ":
            loser.guess(letter)
        assert loser.is_lost and loser.score() == 0
        for category in categories():
            word, hint, chosen = choose_word(category, "medium", random.Random(1))
            assert word.isalpha() and hint and chosen == category
        session = Session()
        session.record(game)
        assert session.streak == 1 and session.score > 0
    except AssertionError as exc:  # pragma: no cover - failure path
        print(f"selftest: FAIL ({exc})")
        return 1
    print("selftest: PASS")
    return 0


def play_interactive(args: argparse.Namespace) -> int:
    rng = random.Random(args.seed)
    session = Session()
    print("Omarchy Hangman — guess the word, one letter at a time.")
    print("Type a letter, 'hint' for a hint, or 'quit' to stop.\n")
    while True:
        game = _new_game(args, rng)
        while not game.is_over:
            print(game.board())
            try:
                raw = input("Your guess: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                print(session.summary())
                return 0
            if raw in ("quit", "exit", "q"):
                print("Goodbye!")
                print(session.summary())
                return 0
            if raw in ("hint", "?", "h"):
                print(game.use_hint())
                continue
            result = game.guess(raw)
            messages = {
                "correct": "Yes! That letter is in the word.",
                "wrong": "No, that letter is not in the word.",
                "repeat": "You already guessed that letter.",
                "invalid": "Please type a single letter A-Z, 'hint', or 'quit'.",
            }
            if result in messages:
                print(messages[result])
        print(game.board())
        points = session.record(game)
        if game.is_won:
            print(f"You won! The word was {game.word} (+{points} points).")
        else:
            print(f"Out of lives. The word was {game.word}.")
        print(session.summary())
        try:
            again = input("Play again? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if again not in ("y", "yes"):
            return 0
        print()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.list_categories:
        print("\n".join(categories()))
        return 0
    if args.selftest:
        return run_selftest()
    if args.demo:
        return run_demo(args)
    return play_interactive(args)


if __name__ == "__main__":
    sys.exit(main())
