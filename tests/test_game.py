import random
import unittest

from omarchy_hangman.game import GALLOWS, HangmanGame, Session, render_gallows
from omarchy_hangman.words import WORD_LISTS, categories, choose_word, pool_for


class TestGame(unittest.TestCase):
    def test_masked_and_win(self):
        g = HangmanGame(word="cat", category="animals")
        self.assertEqual(g.masked, "_ _ _")
        self.assertEqual(g.guess("c"), "correct")
        self.assertEqual(g.masked, "C _ _")
        self.assertEqual(g.guess("a"), "correct")
        self.assertEqual(g.guess("t"), "won")
        self.assertTrue(g.is_won)
        self.assertGreater(g.score(), 0)

    def test_wrong_repeat_invalid_and_loss(self):
        g = HangmanGame(word="DOG", difficulty="hard")  # 5 lives
        self.assertEqual(g.guess("z"), "wrong")
        self.assertEqual(g.guess("Z"), "repeat")
        self.assertEqual(g.guess("1"), "invalid")
        self.assertEqual(g.guess(""), "invalid")
        self.assertEqual(g.guess("ab"), "invalid")
        for letter in "BCFH":
            result = g.guess(letter)
        self.assertEqual(result, "lost")
        self.assertTrue(g.is_lost)
        self.assertEqual(g.remaining, 0)
        self.assertEqual(g.score(), 0)

    def test_difficulty_lives(self):
        self.assertEqual(HangmanGame(word="CAT", difficulty="easy").max_wrong, 8)
        self.assertEqual(HangmanGame(word="CAT", difficulty="medium").max_wrong, 6)
        self.assertEqual(HangmanGame(word="CAT", difficulty="hard").max_wrong, 5)

    def test_hints_cost_points_not_lives(self):
        g = HangmanGame(word="HORSE", hint_text="You can ride it")
        lives = g.remaining
        self.assertIn("ride", g.use_hint())
        self.assertIn("H", g.use_hint())  # second hint reveals a letter
        self.assertEqual(g.remaining, lives)
        self.assertEqual(g.hints_used, 2)
        for letter in "ORSE":
            g.guess(letter)
        self.assertTrue(g.is_won)

    def test_gallows_stages(self):
        self.assertEqual(render_gallows(0, 6), GALLOWS[0])
        self.assertEqual(render_gallows(6, 6), GALLOWS[-1])
        self.assertEqual(render_gallows(99, 6), GALLOWS[-1])
        self.assertEqual(len(GALLOWS), 7)
        with self.assertRaises(ValueError):
            render_gallows(0, 0)

    def test_bad_word_rejected(self):
        with self.assertRaises(ValueError):
            HangmanGame(word="hello world")
        with self.assertRaises(ValueError):
            HangmanGame(word="")

    def test_session_score_and_streak(self):
        s = Session()
        win = HangmanGame(word="CAT")
        for letter in "CAT":
            win.guess(letter)
        points = s.record(win)
        self.assertGreater(points, 0)
        self.assertEqual((s.streak, s.best_streak, s.wins, s.rounds), (1, 1, 1, 1))
        lose = HangmanGame(word="DOG", difficulty="hard")
        for letter in "BCFHJ":
            lose.guess(letter)
        s.record(lose)
        self.assertEqual(s.streak, 0)
        self.assertEqual(s.best_streak, 1)
        self.assertIn("Score:", s.summary())


class TestWords(unittest.TestCase):
    def test_categories_present_and_kid_safe_shape(self):
        self.assertTrue(
            {"animals", "food", "nature", "school", "science", "places", "general"}
            <= set(categories())
        )
        for category, entries in WORD_LISTS.items():
            self.assertGreaterEqual(len(entries), 15, category)
            seen = set()
            for word, hint in entries:
                self.assertTrue(word.isalpha() and word.isupper(), word)
                self.assertTrue(hint.strip(), word)
                self.assertNotIn(word, seen, f"duplicate {word} in {category}")
                seen.add(word)

    def test_seeded_choice_is_deterministic(self):
        a = choose_word("animals", "medium", random.Random(42))
        b = choose_word("animals", "medium", random.Random(42))
        self.assertEqual(a, b)
        self.assertEqual(a[2], "animals")

    def test_difficulty_bands(self):
        self.assertTrue(all(len(w) <= 5 for w, _ in pool_for("animals", "easy")))
        self.assertTrue(all(len(w) >= 7 for w, _ in pool_for("animals", "hard")))

    def test_unknown_category_or_difficulty(self):
        with self.assertRaises(ValueError):
            pool_for("nope", "easy")
        with self.assertRaises(ValueError):
            pool_for("animals", "impossible")


if __name__ == "__main__":
    unittest.main()
