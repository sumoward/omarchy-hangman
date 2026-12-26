import getpass
import io
import subprocess
import sys
import tempfile
import unittest
import warnings
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from omarchy_hangman.cli import build_parser, main
from omarchy_hangman.game import HangmanGame


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(argv)
    return code, out.getvalue()


class TestCli(unittest.TestCase):
    def test_selftest_passes(self):
        code, out = run(["--selftest"])
        self.assertEqual(code, 0)
        self.assertIn("PASS", out)

    def test_optimized_selftest_still_detects_broken_game(self):
        result = subprocess.run(
            [
                sys.executable,
                "-O",
                "-c",
                "from unittest.mock import patch; "
                "from omarchy_hangman.cli import run_selftest; "
                "from omarchy_hangman.game import HangmanGame; "
                "patch.object(HangmanGame, 'guess', return_value='broken').start(); "
                "raise SystemExit(run_selftest())",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("selftest: FAIL (lowercase letter guess)", result.stdout)

    def test_demo_is_deterministic_with_seed(self):
        code_a, out_a = run(["--demo", "--seed", "42", "--category", "animals"])
        code_b, out_b = run(["--demo", "--seed", "42", "--category", "animals"])
        self.assertEqual((code_a, out_a), (code_b, out_b))
        self.assertIn("Demo", out_a)
        self.assertIn("+---+", out_a)  # ASCII gallows drawn

    def test_demo_each_difficulty(self):
        for difficulty in ("easy", "medium", "hard"):
            code, out = run(["--demo", "--seed", "7", "--difficulty", difficulty])
            self.assertEqual(code, 0, difficulty)
            self.assertIn(difficulty, out)

    def test_list_categories(self):
        code, out = run(["--list-categories"])
        self.assertEqual(code, 0)
        for name in ("animals", "food", "school", "general", "space", "sports"):
            self.assertIn(name, out)

    def test_interactive_allows_guessing_h_and_q(self):
        # Regression test: 'h' and 'q' must guess letters H and Q, not trigger hint/quit.
        inputs = iter(["q", "u", "e", "n", "h", "quit"])
        fake_game = HangmanGame(word="QUENCH", category="general", difficulty="medium")
        out = io.StringIO()
        with (
            mock.patch("omarchy_hangman.cli._new_game", return_value=fake_game),
            mock.patch("builtins.input", side_effect=lambda _="": next(inputs)),
            redirect_stdout(out),
        ):
            code = main(["--no-save", "--no-colour"])
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("'Q' is in the word", text)
        self.assertIn("'H' is in the word", text)

    def test_interactive_solve_command(self):
        inputs = iter(["solve horse", "n"])
        fake_game = HangmanGame(word="HORSE", category="animals", difficulty="easy")
        out = io.StringIO()
        with (
            mock.patch("omarchy_hangman.cli._new_game", return_value=fake_game),
            mock.patch("builtins.input", side_effect=lambda _="": next(inputs)),
            redirect_stdout(out),
        ):
            code = main(["--no-save", "--no-colour"])
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("You won!", text)

    def test_non_ascii_guesses_are_invalid_without_costing_a_life(self):
        for guess, feedback in (
            ("K", "Please type a letter A-Z"),
            ("milKs", "Please type a letter A-Z"),
            ("SOLVE PICK", "Usage: solve <word> (letters A-Z only)."),
            ("solve ß", "Usage: solve <word> (letters A-Z only)."),
        ):
            with self.subTest(guess=guess):
                game = HangmanGame(word="HORSE", difficulty="easy")
                with (
                    mock.patch("omarchy_hangman.cli._new_game", return_value=game),
                    mock.patch("builtins.input", side_effect=[guess, "quit"]),
                ):
                    code, out = run(["--no-save", "--no-colour"])
                self.assertEqual(code, 0)
                self.assertIn(feedback, out)
                self.assertEqual(game.remaining, 8)
                self.assertEqual(game.masked, "_ _ _ _ _")

    def test_stats_save_failure_warns_without_interrupting_the_game(self):
        inputs = ["solve horse", "n"]
        fake_game = HangmanGame(word="HORSE", category="animals")
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            data_path = Path(tmp) / "omarchy-hangman"
            data_path.touch()
            with (
                mock.patch.dict("os.environ", {"XDG_DATA_HOME": tmp}),
                mock.patch("omarchy_hangman.cli._new_game", return_value=fake_game),
                mock.patch("builtins.input", side_effect=inputs),
                redirect_stderr(err),
            ):
                code, out = run(["--no-colour"])
        self.assertEqual(code, 0)
        self.assertIn("You won!", out)
        self.assertIn("Warning: could not save all-time stats.", err.getvalue())

    def test_two_player_stops_if_terminal_echo_cannot_be_disabled(self):
        def warn_and_read(_prompt):
            warnings.warn("echo unavailable", getpass.GetPassWarning)
            self.fail("Read the secret without hidden input")

        err = io.StringIO()
        with (
            mock.patch("omarchy_hangman.cli.getpass.getpass", side_effect=warn_and_read),
            mock.patch("builtins.input") as prompt,
            redirect_stderr(err),
        ):
            code, out = run(["--two-player", "--no-save"])
        self.assertEqual(code, 0)
        self.assertIn("Hidden input is unavailable: cannot disable terminal echo.", err.getvalue())
        self.assertNotIn("Hand the keyboard", out)
        prompt.assert_not_called()

    def test_two_player_removes_terminal_sequences_from_clue(self):
        clue = "\x00\x1b[31mPet\x1b[0m \x1b]0;title\x07écho\x9b0m\x7f"
        with (
            mock.patch("omarchy_hangman.cli.getpass.getpass", return_value="horse"),
            mock.patch("builtins.input", side_effect=[clue, "hint", "solve horse", "n"]),
        ):
            code, out = run(["--two-player", "--no-save", "--no-colour"])
        self.assertEqual(code, 0)
        self.assertIn("Hint: Pet écho", out)
        self.assertIn("Clue: Pet écho", out)
        self.assertNotIn("title", out)
        for control in ("\x00", "\x1b", "\x07", "\x9b", "\x7f"):
            self.assertNotIn(control, out)

    def test_two_player_clue_can_sanitize_to_empty(self):
        with (
            mock.patch("omarchy_hangman.cli.getpass.getpass", return_value="horse"),
            mock.patch("builtins.input", side_effect=["\x1b[0m\x07 ", "hint", "quit"]),
        ):
            code, out = run(["--two-player", "--no-save", "--no-colour"])
        self.assertEqual(code, 0)
        self.assertIn("Hint: the word contains the letter H.", out)
        self.assertNotIn("Clue:", out)

    def test_bare_solve_and_two_player_category_have_specific_feedback(self):
        inputs = ["", "solve", "category", "category animals", "solve horse", "n"]
        with (
            mock.patch("omarchy_hangman.cli.getpass.getpass", return_value="horse"),
            mock.patch("builtins.input", side_effect=inputs),
        ):
            code, out = run(["--two-player", "--no-save", "--no-colour"])
        self.assertEqual(code, 0)
        self.assertIn("Usage: solve <word>", out)
        self.assertEqual(out.count("Categories are not used in two-player mode."), 2)
        self.assertNotIn("Category set", out)
        self.assertIn("You won!", out)

    def test_parser_defaults_and_choices(self):
        args = build_parser().parse_args([])
        self.assertEqual(args.category, "any")
        self.assertEqual(args.difficulty, "medium")
        with self.assertRaises(SystemExit):
            build_parser().parse_args(["--difficulty", "impossible"])


if __name__ == "__main__":
    unittest.main()
