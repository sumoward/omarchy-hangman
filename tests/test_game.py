import io
import os
import random
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from omarchy_hangman.game import (
    GALLOWS,
    HangmanGame,
    LifetimeStats,
    Session,
    render_gallows,
    should_colour,
)
from omarchy_hangman.words import WORD_LISTS, categories, choose_word, pool_for


class FakeTTY(io.StringIO):
    def isatty(self):
        return True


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

    def test_full_word_solve(self):
        g = HangmanGame(word="QUILT", difficulty="medium")
        self.assertEqual(g.guess_word("WRONG"), "wrong")
        self.assertEqual(g.guess_word("WRONG"), "repeat")
        self.assertEqual(g.remaining, 5)
        self.assertEqual(g.guess_word("123"), "invalid")
        self.assertEqual(g.guess_word("quilt"), "won")
        self.assertTrue(g.is_won)
        self.assertGreater(g.score(), 0)

    def test_non_ascii_guesses_rejected_before_uppercasing(self):
        game = HangmanGame(word="HORSE", difficulty="easy")
        for guess in ("K", "ß", "ſ"):
            with self.subTest(letter=guess):
                self.assertEqual(game.guess(guess), "invalid")
        for guess in ("PICK", "ß", "horſe"):
            with self.subTest(word=guess):
                self.assertEqual(game.guess_word(guess), "invalid")
        self.assertEqual(game.remaining, 8)
        self.assertEqual(game.masked, "_ _ _ _ _")

    def test_difficulty_lives(self):
        self.assertEqual(HangmanGame(word="CAT", difficulty="easy").max_wrong, 8)
        self.assertEqual(HangmanGame(word="CAT", difficulty="medium").max_wrong, 6)
        self.assertEqual(HangmanGame(word="CAT", difficulty="hard").max_wrong, 5)

    def test_hints_cost_points_not_lives(self):
        g = HangmanGame(word="HORSE", hint_text="You can ride it")
        lives = g.remaining
        self.assertIn("ride", g.use_hint())
        self.assertTrue(g.clue_shown)
        self.assertIn("ride", g.board())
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
        # Intermediate mistakes never show the final losing stage early.
        self.assertNotEqual(render_gallows(7, 8), GALLOWS[-1])
        self.assertNotEqual(render_gallows(1, 8), GALLOWS[0])
        with self.assertRaises(ValueError):
            render_gallows(0, 0)

    def test_keyboard_strip_and_board_colour(self):
        g = HangmanGame(word="CAT")
        g.guess("C")
        g.guess("Z")
        plain = g.board(colour=False, show_keyboard=True)
        self.assertNotIn("\033[", plain)
        self.assertIn("[C]", plain)
        coloured = g.board(colour=True, show_keyboard=True)
        self.assertIn("\033[", coloured)

    def test_colour_policy(self):
        self.assertFalse(should_colour(FakeTTY(), no_colour=True, force_colour=True))
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(should_colour(FakeTTY()))
            self.assertTrue(should_colour(io.StringIO(), force_colour=True))
        env = {k: v for k, v in os.environ.items() if k.upper() not in ("NO_COLOR", "TERM")}
        with mock.patch.dict(os.environ, {**env, "TERM": "dumb"}, clear=True):
            self.assertFalse(should_colour(FakeTTY()))
        with mock.patch.dict(os.environ, {**env, "TERM": "xterm-256color"}, clear=True):
            self.assertFalse(should_colour(io.StringIO()))
            self.assertTrue(should_colour(FakeTTY()))

    def test_bad_word_rejected(self):
        with self.assertRaises(ValueError):
            HangmanGame(word="hello world")
        with self.assertRaises(ValueError):
            HangmanGame(word="")

    def test_non_ascii_secret_rejected_before_uppercasing(self):
        for word in ("CAFÉ", "ſun", "ß"):
            with self.subTest(word=word), self.assertRaises(ValueError):
                HangmanGame(word=word)
        self.assertEqual(HangmanGame(word=" dog ").word, "DOG")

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

    def test_lifetime_stats_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.json"
            stats = LifetimeStats.load(path)
            self.assertEqual(stats.games_played, 0)
            g = HangmanGame(word="CAT", category="animals")
            for c in "CAT":
                g.guess(c)
            stats.record(g)
            self.assertTrue(stats.save(path))
            reloaded = LifetimeStats.load(path)
            self.assertEqual(reloaded.wins, 1)
            self.assertEqual(reloaded.category_wins["animals"], 1)
            self.assertIn("All-Time Stats", reloaded.format_report())

    def test_lifetime_stats_defaults_for_invalid_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.json"
            for contents in ("", "{", "null", "[]", "{}"):
                with self.subTest(contents=contents):
                    path.write_text(contents, encoding="utf-8")
                    self.assertEqual(LifetimeStats.load(path), LifetimeStats())

            path.write_text(
                '{"games_played": 8, "wins": null, "total_score": "30", '
                '"best_round_score": true, "current_streak": -1, "best_streak": 1.5, '
                '"category_wins": {"animals": 2, "school": false, "general": -2}}',
                encoding="utf-8",
            )
            self.assertEqual(
                LifetimeStats.load(path),
                LifetimeStats(games_played=8, category_wins={"animals": 2}),
            )

    def test_lifetime_stats_repairs_inconsistent_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.json"
            path.write_text(
                '{"games_played": null, "wins": 5, "current_streak": 3, "best_streak": 1}',
                encoding="utf-8",
            )
            stats = LifetimeStats.load(path)
            self.assertEqual(stats.games_played, 5)
            self.assertEqual(stats.wins, 5)
            self.assertEqual(stats.current_streak, 3)
            self.assertEqual(stats.best_streak, 3)
            self.assertIn("5 (100%)", stats.format_report())

    def test_atomic_stats_save_leaves_old_file_untouched_until_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.json"
            old_stats = LifetimeStats(games_played=1)
            new_stats = LifetimeStats(games_played=2)
            self.assertTrue(old_stats.save(path))
            replace = os.replace

            def replace_stats(source, target):
                self.assertNotEqual(source, path)
                self.assertEqual(source.parent, path.parent)
                self.assertEqual(target, path)
                self.assertEqual(LifetimeStats.load(path), old_stats)
                self.assertEqual(LifetimeStats.load(source), new_stats)
                replace(source, target)

            with mock.patch("omarchy_hangman.game.os.replace", side_effect=replace_stats) as patched:
                self.assertTrue(new_stats.save(path))
            patched.assert_called_once()
            self.assertEqual(LifetimeStats.load(path), new_stats)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_failed_stats_replace_preserves_old_file_and_removes_temporary_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.json"
            old_stats = LifetimeStats(games_played=1)
            self.assertTrue(old_stats.save(path))
            with mock.patch("omarchy_hangman.game.os.replace", side_effect=OSError):
                self.assertFalse(LifetimeStats(games_played=2).save(path))
            self.assertEqual(LifetimeStats.load(path), old_stats)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_atomic_stats_save_preserves_existing_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.json"
            self.assertTrue(LifetimeStats().save(path))
            path.chmod(0o640)
            updated = LifetimeStats(games_played=2)
            self.assertTrue(updated.save(path))
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o640)
            self.assertEqual(LifetimeStats.load(path), updated)

    def test_atomic_stats_save_updates_symlink_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            target = directory / "shared" / "game-stats.json"
            path = directory / "stats.json"
            self.assertTrue(LifetimeStats(games_played=1).save(target))
            path.symlink_to(target.relative_to(directory))
            updated = LifetimeStats(games_played=2)
            self.assertTrue(updated.save(path))
            self.assertTrue(path.is_symlink())
            self.assertEqual(LifetimeStats.load(target), updated)

    def test_atomic_stats_save_rejects_broken_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            path = directory / "stats.json"
            path.symlink_to("missing.json")
            self.assertFalse(LifetimeStats().save(path))
            self.assertTrue(path.is_symlink())
            self.assertEqual(list(directory.iterdir()), [path])

    def test_atomic_stats_save_preserves_symlink_loop(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.json"
            path.symlink_to(path.name)
            self.assertFalse(LifetimeStats().save(path))
            self.assertTrue(path.is_symlink())
            self.assertEqual(list(path.parent.iterdir()), [path])


class TestWords(unittest.TestCase):
    def test_categories_present_and_kid_safe_shape(self):
        self.assertTrue(
            {"animals", "food", "nature", "school", "science", "places", "general", "space", "sports"}
            <= set(categories())
        )
        for category, entries in WORD_LISTS.items():
            self.assertGreaterEqual(len(entries), 25, category)
            seen = set()
            for word, hint in entries:
                self.assertTrue(word.isalpha() and word.isupper() and word.isascii(), word)
                self.assertTrue(hint.strip(), word)
                self.assertNotIn(word, seen, f"duplicate {word} in {category}")
                seen.add(word)

    def test_seeded_choice_is_deterministic(self):
        a = choose_word("animals", "medium", random.Random(42))
        b = choose_word("animals", "medium", random.Random(42))
        self.assertEqual(a, b)
        self.assertEqual(a[2], "animals")

    def test_exclude_avoids_repeats(self):
        pool = pool_for("animals", "easy")
        first = pool[0][0]
        for seed in range(20):
            word, _, _ = choose_word("animals", "easy", random.Random(seed), exclude=[first])
            self.assertNotEqual(word, first)

    def test_exhausted_pool_still_avoids_most_recent_word(self):
        pool = pool_for("animals", "easy")
        recent = [word.lower() for word, _ in pool]
        for seed in range(len(pool)):
            word, _, _ = choose_word("animals", "easy", random.Random(seed), exclude=iter(recent))
            self.assertNotEqual(word, recent[-1].upper())

    def test_exhausted_single_word_pool_can_reuse_word(self):
        only = ("CAT", "A small pet that purrs")
        with mock.patch("omarchy_hangman.words.pool_for", return_value=(only,)):
            self.assertEqual(choose_word("animals", exclude=["CAT"]), (*only, "animals"))
            self.assertEqual(choose_word("animals", exclude=iter(())), (*only, "animals"))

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
