"""Core Hangman rules: pure logic, no terminal I/O, fully unit-testable."""

from __future__ import annotations

import json
import os
import stat
import string
import sys
import tempfile
from contextlib import suppress
from dataclasses import dataclass, field
from pathlib import Path

from .words import MAX_WRONG

ALPHABET = string.ascii_uppercase

# Seven ASCII stages, from empty gallows to the finished drawing.
GALLOWS: tuple[str, ...] = (
    "  +---+\n  |   |\n      |\n      |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n      |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n  |   |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|   |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n      |\n=========",
)

ANSI = {
    "title": "\033[1;36m",
    "good": "\033[1;32m",
    "bad": "\033[1;31m",
    "warn": "\033[1;33m",
    "dim": "\033[2;90m",
    "bold": "\033[1m",
    "gallows": "\033[33m",
    "word": "\033[1;97m",
}
ANSI_RESET = "\033[0m"


def should_colour(
    stream=None, no_colour: bool = False, force_colour: bool = False
) -> bool:
    """Decide whether to emit ANSI colour, honouring NO_COLOR and TERM=dumb."""
    if no_colour:
        return False
    if force_colour:
        return True
    if "NO_COLOR" in os.environ:
        return False
    if os.environ.get("TERM", "") == "dumb":
        return False
    stream = sys.stdout if stream is None else stream
    isatty = getattr(stream, "isatty", None)
    return bool(isatty and isatty())


def _paint(text: str, style: str, colour: bool) -> str:
    if not colour or style not in ANSI:
        return text
    return f"{ANSI[style]}{text}{ANSI_RESET}"


def render_gallows(wrong: int, max_wrong: int) -> str:
    """ASCII gallows for *wrong* mistakes out of *max_wrong* allowed.

    The seven drawings are scaled to whatever allowance the difficulty
    gives, so the final drawing always means the game is lost.
    """
    if max_wrong < 1:
        raise ValueError("max_wrong must be at least 1")
    wrong = max(0, min(wrong, max_wrong))
    if wrong == 0:
        return GALLOWS[0]
    if wrong >= max_wrong:
        return GALLOWS[-1]
    stage = round(wrong / max_wrong * (len(GALLOWS) - 1))
    stage = max(1, min(stage, len(GALLOWS) - 2))
    return GALLOWS[stage]


@dataclass
class HangmanGame:
    """One round of Hangman."""

    word: str
    category: str = "general"
    hint_text: str = ""
    difficulty: str = "medium"
    max_wrong: int | None = None
    guessed: set[str] = field(default_factory=set)
    wrong_guesses: list[str] = field(default_factory=list)
    wrong_words: list[str] = field(default_factory=list)
    hints_used: int = 0
    clue_shown: bool = False

    def __post_init__(self) -> None:
        word = self.word.strip()
        if not word.isascii() or not word.isalpha():
            raise ValueError("word must contain letters A-Z only")
        self.word = word.upper()
        if self.max_wrong is None:
            self.max_wrong = MAX_WRONG.get(self.difficulty, 6)

    @property
    def masked(self) -> str:
        """The word with unguessed letters shown as underscores."""
        return " ".join(c if c in self.guessed else "_" for c in self.word)

    @property
    def is_won(self) -> bool:
        return all(c in self.guessed for c in self.word)

    @property
    def is_lost(self) -> bool:
        return len(self.wrong_guesses) >= (self.max_wrong or 6) and not self.is_won

    @property
    def is_over(self) -> bool:
        return self.is_won or self.is_lost

    @property
    def remaining(self) -> int:
        return max(0, (self.max_wrong or 6) - len(self.wrong_guesses))

    @property
    def remaining_letters(self) -> str:
        """Untried letters A-Z, in alphabetical order."""
        tried = self.guessed | set(self.wrong_guesses)
        return "".join(c for c in ALPHABET if c not in tried)

    def guess(self, letter: str) -> str:
        """Guess one letter.

        Returns one of ``correct``, ``wrong``, ``repeat``, ``invalid``,
        ``won`` or ``lost``.
        """
        letter = (letter or "").strip()
        if len(letter) != 1 or not letter.isascii() or not letter.isalpha():
            return "invalid"
        letter = letter.upper()
        if self.is_over:
            return "won" if self.is_won else "lost"
        if letter in self.guessed or letter in self.wrong_guesses:
            return "repeat"
        if letter in self.word:
            self.guessed.add(letter)
            return "won" if self.is_won else "correct"
        self.wrong_guesses.append(letter)
        return "lost" if self.is_lost else "wrong"

    def guess_word(self, attempt: str) -> str:
        """Attempt to solve the whole word at once.

        Returns ``won``, ``wrong``, ``repeat``, ``invalid``, or ``lost``.
        A wrong full-word attempt costs one life.
        """
        cleaned = (attempt or "").strip()
        if len(cleaned) < 2 or not cleaned.isascii() or not cleaned.isalpha():
            return "invalid"
        cleaned = cleaned.upper()
        if self.is_over:
            return "won" if self.is_won else "lost"
        if cleaned == self.word:
            self.guessed.update(self.word)
            return "won"
        if cleaned in self.wrong_words:
            return "repeat"
        self.wrong_words.append(cleaned)
        self.wrong_guesses.append(cleaned)
        return "lost" if self.is_lost else "wrong"

    def use_hint(self) -> str:
        """Take a hint. First the clue, then a revealed letter.

        Each hint costs points (see :meth:`score`) but never a life.
        """
        if self.is_over:
            return "The round is over."
        self.hints_used += 1
        if self.hints_used == 1 and self.hint_text:
            self.clue_shown = True
            return f"Hint: {self.hint_text}"
        for c in self.word:
            if c not in self.guessed:
                self.guessed.add(c)
                if self.is_won:
                    return f"Hint: the letter {c} completes the word!"
                return f"Hint: the word contains the letter {c}."
        return "No hint left to give."

    def score(self) -> int:
        """Points for this round: 0 unless won."""
        if not self.is_won:
            return 0
        points = 100 + self.remaining * 10 - len(self.wrong_guesses) * 5
        points -= self.hints_used * 15
        points += {"easy": 0, "medium": 25, "hard": 50}.get(self.difficulty, 0)
        return max(10, points)

    def lives_meter(self, colour: bool = False) -> str:
        """Visual remaining-lives bar alongside numeric count."""
        total = self.max_wrong or 6
        filled = "#" * self.remaining
        empty = "." * (total - self.remaining)
        bar = f"[{filled}{empty}]"
        if colour:
            style = "bad" if self.remaining <= 2 else ("warn" if self.remaining <= 3 else "good")
            bar = _paint(bar, style, True)
        return f"{bar} ({self.remaining}/{total})"

    def keyboard_strip(self, colour: bool = False) -> str:
        """Show the A-Z keyboard with tried letters clearly marked."""
        wrong_single = {g for g in self.wrong_guesses if len(g) == 1}
        rows = (ALPHABET[:13], ALPHABET[13:])
        rendered_rows = []
        for row in rows:
            tokens = []
            for ch in row:
                if ch in self.guessed:
                    tokens.append(_paint(ch, "good", colour) if colour else f"[{ch}]")
                elif ch in wrong_single:
                    tokens.append(_paint(".", "dim", colour) if colour else ".")
                else:
                    tokens.append(_paint(ch, "bold", colour) if colour else ch)
            rendered_rows.append(" ".join(tokens))
        return "\n".join(rendered_rows)

    def board(self, colour: bool = False, show_keyboard: bool = False) -> str:
        """Render the board. Plain text by default for screen readers/CI."""
        wrong = ", ".join(self.wrong_guesses) or "none"
        gallows = render_gallows(len(self.wrong_guesses), self.max_wrong or 6)
        gallows_style = "bad" if self.is_lost else ("good" if self.is_won else "gallows")
        lines = [
            _paint(gallows, gallows_style, colour),
            f"Category: {_paint(self.category, 'title', colour)}   "
            f"Difficulty: {_paint(self.difficulty, 'warn', colour)}",
            f"Word ({len(self.word)} letters): {_paint(self.masked, 'word', colour)}",
        ]
        if self.clue_shown and self.hint_text:
            lines.append(f"Clue: {_paint(self.hint_text, 'warn', colour)}")
        lines.append(
            f"Wrong guesses: {_paint(wrong, 'bad', colour) if self.wrong_guesses else wrong}   "
            f"Lives left: {self.remaining}  {self.lives_meter(colour=colour)}"
        )
        if show_keyboard:
            lines.append("Letters:")
            lines.append(self.keyboard_strip(colour=colour))
        return "\n".join(lines)


@dataclass
class Session:
    """Running score and streak across rounds."""

    score: int = 0
    streak: int = 0
    best_streak: int = 0
    rounds: int = 0
    wins: int = 0

    def record(self, game: HangmanGame) -> int:
        """Record a finished round; returns the points earned."""
        self.rounds += 1
        points = game.score()
        self.score += points
        if game.is_won:
            self.wins += 1
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
        else:
            self.streak = 0
        return points

    def summary(self) -> str:
        return (
            f"Score: {self.score}   Streak: {self.streak} "
            f"(best {self.best_streak})   Won {self.wins}/{self.rounds}"
        )


def default_stats_path() -> Path:
    """Return the XDG-compliant local stats file path."""
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / "omarchy-hangman" / "stats.json"


@dataclass
class LifetimeStats:
    """Offline lifetime statistics stored locally as JSON."""

    games_played: int = 0
    wins: int = 0
    total_score: int = 0
    best_round_score: int = 0
    current_streak: int = 0
    best_streak: int = 0
    category_wins: dict[str, int] = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path | None = None) -> LifetimeStats:
        target = path or default_stats_path()
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            return cls()
        if not isinstance(data, dict):
            return cls()

        def is_count(value: object) -> bool:
            return type(value) is int and value >= 0

        def count(field: str) -> int:
            value = data.get(field)
            return value if is_count(value) else 0

        wins = count("wins")
        current_streak = count("current_streak")
        cat_wins = data.get("category_wins")
        return cls(
            games_played=max(count("games_played"), wins),
            wins=wins,
            total_score=count("total_score"),
            best_round_score=count("best_round_score"),
            current_streak=current_streak,
            best_streak=max(count("best_streak"), current_streak),
            category_wins={
                k: v for k, v in cat_wins.items() if is_count(v)
            } if isinstance(cat_wins, dict) else {},
        )

    def save(self, path: Path | None = None) -> bool:
        target = path or default_stats_path()
        temporary = None
        try:
            if target.is_symlink():
                try:
                    target = target.resolve(strict=True)
                except RuntimeError:
                    return False
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=target.parent, delete=False
            ) as handle:
                temporary = Path(handle.name)
                json.dump(
                    {
                        "games_played": self.games_played,
                        "wins": self.wins,
                        "total_score": self.total_score,
                        "best_round_score": self.best_round_score,
                        "current_streak": self.current_streak,
                        "best_streak": self.best_streak,
                        "category_wins": self.category_wins,
                    },
                    handle,
                    indent=2,
                    sort_keys=True,
                )
                handle.write("\n")
            if target.exists():
                os.chmod(temporary, stat.S_IMODE(target.stat().st_mode))
            os.replace(temporary, target)
            temporary = None
            return True
        except OSError:
            return False
        finally:
            if temporary is not None:
                with suppress(OSError):
                    temporary.unlink()

    def record(self, game: HangmanGame) -> None:
        self.games_played += 1
        pts = game.score()
        self.total_score += pts
        if game.is_won:
            self.wins += 1
            self.best_round_score = max(self.best_round_score, pts)
            self.current_streak += 1
            self.best_streak = max(self.best_streak, self.current_streak)
            self.category_wins[game.category] = self.category_wins.get(game.category, 0) + 1
        else:
            self.current_streak = 0

    def format_report(self) -> str:
        rate = (self.wins / self.games_played * 100) if self.games_played else 0.0
        lines = [
            "Omarchy Hangman — All-Time Stats",
            "--------------------------------",
            f"Games played:     {self.games_played}",
            f"Wins:             {self.wins} ({rate:.0f}%)",
            f"Total score:      {self.total_score}",
            f"Best round score: {self.best_round_score}",
            f"Current streak:   {self.current_streak} (best {self.best_streak})",
        ]
        if self.category_wins:
            top = ", ".join(
                f"{cat}: {count}"
                for cat, count in sorted(
                    self.category_wins.items(), key=lambda kv: (-kv[1], kv[0])
                )
            )
            lines.append(f"Wins by category: {top}")
        return "\n".join(lines)
