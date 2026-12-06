"""Recommend films by overlap with a selected title or genre preference."""
import argparse
from catalogue import GENRES, load_catalogue


def similarity(a, b):
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def rank(movies, preferences, limit=10, exclude_ids=()):
    preferences = frozenset(preferences)
    if not preferences or not preferences.issubset(GENRES) or limit < 1:
        raise ValueError("Supply valid genres and a positive limit")
    excluded = set(exclude_ids)
    candidates = []
    for movie in movies:
        shared = preferences & movie.genres
        if movie.row_id in excluded or not shared:
            continue
        candidates.append((similarity(preferences, movie.genres), movie, sorted(shared)))
    candidates.sort(key=lambda r: (-r[0], r[1].title.casefold(), r[1].row_id))
    return [{"row_id": m.row_id, "title": m.title, "score": score,
             "shared_genres": shared, "genres": sorted(m.genres)}
            for score, m, shared in candidates[:limit]]


def find_movie(movies, title=None, row_id=None):
    if row_id is not None:
        matches = [m for m in movies if m.row_id == row_id]
    else:
        matches = [m for m in movies if m.title.casefold() == title.strip().casefold()]
    if len(matches) != 1:
        details = ", ".join(m.row_id for m in matches)
        raise ValueError(f"Expected one matching film; found {len(matches)}. IDs: {details}")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_mutually_exclusive_group(required=True)
    choices.add_argument("--title")
    choices.add_argument("--id")
    choices.add_argument("--genres", nargs="+", choices=GENRES)
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    movies, _ = load_catalogue()
    try:
        if args.genres:
            results = rank(movies, args.genres, args.limit)
        else:
            seed = find_movie(movies, args.title, args.id)
            excluded = [m.row_id for m in movies if m.title.casefold() == seed.title.casefold()]
            results = rank(movies, seed.genres, args.limit, excluded)
    except ValueError as error:
        parser.error(str(error))
    for result in results:
        print(f"{result['score']:.3f} | {result['title']} [{result['row_id']}] | "
              f"shared: {', '.join(result['shared_genres'])}")


if __name__ == "__main__":
    main()
