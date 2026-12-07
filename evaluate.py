"""Evaluate genre completion, a metadata proxy rather than user satisfaction."""
import hashlib
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from catalogue import GENRES, SOURCE_BLOB, load_catalogue
from recommend import find_movie, rank


def split_catalogue(movies):
    train, test = [], []
    for movie in movies:
        digest = hashlib.sha256(movie.title.strip().casefold().encode()).digest()
        (test if int.from_bytes(digest[:8], "big") % 5 == 0 else train).append(movie)
    return train, test


def fit_counts(movies):
    singles, pairs = Counter(), Counter()
    for movie in movies:
        singles.update(movie.genres)
        pairs.update(combinations(sorted(movie.genres), 2))
    return singles, pairs


def genre_predictions(known, singles, pairs, conditional):
    def score(label):
        if not conditional:
            return singles[label]
        # Laplace smoothing avoids zero probabilities for sparse pairs.
        return sum((pairs[tuple(sorted((g, label)))] + 1) / (singles[g] + 2)
                   for g in sorted(known)) / len(known)
    return sorted(set(GENRES) - known, key=lambda g: (-score(g), g))


def evaluate(movies):
    train, test = split_catalogue(movies)
    if not train or not test:
        raise ValueError("Need nonempty training and test sets")
    singles, pairs = fit_counts(train)
    totals = {"popularity": [0, 0, 0.0], "cooccurrence": [0, 0, 0.0]}
    queries = 0
    for movie in test:
        if len(movie.genres) < 2:
            continue
        for hidden in sorted(movie.genres):
            known = movie.genres - {hidden}
            queries += 1
            for name, conditional in (("popularity", False), ("cooccurrence", True)):
                predicted = genre_predictions(known, singles, pairs, conditional)
                position = predicted.index(hidden) + 1
                totals[name][0] += position == 1
                totals[name][1] += position <= 3
                totals[name][2] += 1 / position
    if not queries:
        raise ValueError("No multi-genre test films")
    return {"train_movies": len(train), "test_movies": len(test), "queries": queries,
            "test_multigenre_movies": sum(len(m.genres) >= 2 for m in test),
            "metrics": {name: {"top1": t[0]/queries, "top3": t[1]/queries,
                               "mrr": t[2]/queries} for name, t in totals.items()}}


def main():
    movies, audit = load_catalogue()
    result = {"source_blob": SOURCE_BLOB, "catalogue": audit, "evaluation": evaluate(movies)}
    # Seed is present in the source catalogue. Keep output to titles and genre labels.
    seed = find_movie(movies, title="The Godfather")
    excluded = [m.row_id for m in movies if m.title.casefold() == seed.title.casefold()]
    result["example"] = {"title": seed.title, "genres": sorted(seed.genres),
                         "recommendations": rank(movies, seed.genres, 5, excluded, seed.overview)}
    output = Path("results")
    output.mkdir(exist_ok=True)
    (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
