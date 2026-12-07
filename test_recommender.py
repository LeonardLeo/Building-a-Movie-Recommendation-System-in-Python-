import csv
import tempfile
import unittest
from pathlib import Path

from catalogue import GENRES, Movie, load_catalogue
from evaluate import fit_counts, genre_predictions, split_catalogue
from recommend import find_movie, rank, similarity
from text_similarity import text_scores


class RecommenderTests(unittest.TestCase):
    def setUp(self):
        self.movies = [
            Movie("1", "Film", frozenset({"Drama", "Crime"})),
            Movie("2", "Film", frozenset({"Drama", "Crime"})),
            Movie("3", "Another", frozenset({"Drama", "Crime", "Action"})),
            Movie("4", "Unrelated", frozenset({"Comedy"})),
        ]

    def test_similarity(self):
        self.assertAlmostEqual(similarity({"Crime", "Drama"}, {"Crime"}), 0.5)

    def test_rank_and_exclusion(self):
        result = rank(self.movies, {"Crime", "Drama"}, exclude_ids={"1", "2"})
        self.assertEqual([r["row_id"] for r in result], ["3"])
        self.assertAlmostEqual(result[0]["score"], 2/3)

    def test_plot_similarity_breaks_genre_ties(self):
        movies = [Movie("1", "A", frozenset({"Crime"}), "bank robbery"),
                  Movie("2", "B", frozenset({"Crime"}), "space journey")]
        result = rank(movies, {"Crime"}, query_text="space journey")
        self.assertEqual(result[0]["row_id"], "2")
        self.assertAlmostEqual(result[0]["plot_similarity"], 1.0)
        self.assertEqual(text_scores("", ["bank robbery"]), [0.0])

    def test_ambiguous_title(self):
        with self.assertRaises(ValueError):
            find_movie(self.movies, title="film")
        self.assertEqual(find_movie(self.movies, row_id="2").row_id, "2")

    def test_invalid_genre(self):
        with self.assertRaises(ValueError):
            rank(self.movies, {"Invalid"})

    def test_title_disjoint_split(self):
        train, test = split_catalogue(self.movies)
        self.assertFalse({m.title.casefold() for m in train} &
                         {m.title.casefold() for m in test})

    def test_known_genre_excluded_from_prediction(self):
        singles, pairs = fit_counts(self.movies)
        predictions = genre_predictions({"Drama"}, singles, pairs, True)
        self.assertEqual(predictions[0], "Crime")
        self.assertNotIn("Drama", predictions)

    def test_catalogue_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.csv"
            fields = ["", "genre_ids", "overview", "title", *GENRES]
            row = {"": "1", "genre_ids": "['Crime']", "overview": "",
                   "title": "Film", **{g: int(g == "Crime") for g in GENRES}}
            with path.open("w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                writer.writerow(row)
            movies, audit = load_catalogue(path, require_original=False)
            self.assertEqual(movies[0].genres, {"Crime"})
            self.assertEqual(audit["missing_overview"], 1)
            with self.assertRaises(ValueError):
                load_catalogue(path)


if __name__ == "__main__":
    unittest.main()
