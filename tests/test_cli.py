import io
import unittest
from contextlib import redirect_stdout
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

    def test_parser_defaults_and_choices(self):
        args = build_parser().parse_args([])
        self.assertEqual(args.category, "any")
        self.assertEqual(args.difficulty, "medium")
        with self.assertRaises(SystemExit):
            build_parser().parse_args(["--difficulty", "impossible"])


if __name__ == "__main__":
    unittest.main()
