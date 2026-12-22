"""Core Hangman rules: pure logic, no I/O, fully unit-testable."""

from __future__ import annotations

from dataclasses import dataclass, field

from .words import MAX_WRONG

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


def render_gallows(wrong: int, max_wrong: int) -> str:
    """ASCII gallows for *wrong* mistakes out of *max_wrong* allowed.

    The seven drawings are scaled to whatever allowance the difficulty
    gives, so the final drawing always means the game is lost.
    """
    if max_wrong < 1:
        raise ValueError("max_wrong must be at least 1")
    wrong = max(0, min(wrong, max_wrong))
    stage = round(wrong / max_wrong * (len(GALLOWS) - 1))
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
    hints_used: int = 0

    def __post_init__(self) -> None:
        self.word = self.word.strip().upper()
        if not self.word or not self.word.isalpha():
            raise ValueError("word must contain letters only")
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

    def guess(self, letter: str) -> str:
        """Guess one letter.

        Returns one of ``correct``, ``wrong``, ``repeat``, ``invalid``,
        ``won`` or ``lost``.
        """
        letter = (letter or "").strip().upper()
        if len(letter) != 1 or not letter.isalpha():
            return "invalid"
        if self.is_over:
            return "won" if self.is_won else "lost"
        if letter in self.guessed or letter in self.wrong_guesses:
            return "repeat"
        if letter in self.word:
            self.guessed.add(letter)
            return "won" if self.is_won else "correct"
        self.wrong_guesses.append(letter)
        return "lost" if self.is_lost else "wrong"

    def use_hint(self) -> str:
        """Take a hint. First the clue, then a revealed letter.

        Each hint costs points (see :meth:`score`) but never a life.
        """
        if self.is_over:
            return "The round is over."
        self.hints_used += 1
        if self.hints_used == 1 and self.hint_text:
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

    def board(self) -> str:
        """Plain-text board, friendly to screen readers and dumb terminals."""
        wrong = ", ".join(self.wrong_guesses) or "none"
        return (
            f"{render_gallows(len(self.wrong_guesses), self.max_wrong or 6)}\n"
            f"Category: {self.category}   Difficulty: {self.difficulty}\n"
            f"Word ({len(self.word)} letters): {self.masked}\n"
            f"Wrong guesses: {wrong}   Lives left: {self.remaining}"
        )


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
