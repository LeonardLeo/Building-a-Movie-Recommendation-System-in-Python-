"""Load the original movie catalogue using explicit genre fields."""
import ast
import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path

SOURCE = Path(__file__).with_name("movies_genre.csv")
SOURCE_BLOB = "9d463f8d85d8e38648b150eb2b40592509f9a096"
GENRES = ("Western", "Romance", "Horror", "TV Movie", "Fantasy", "Drama",
          "Science Fiction", "War", "Music", "History", "Thriller", "Comedy",
          "Crime", "Mystery", "Action", "Animation", "Family", "Adventure")


@dataclass(frozen=True)
class Movie:
    row_id: str
    title: str
    genres: frozenset
    overview: str = ""


def git_blob_sha(path):
    data = Path(path).read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def load_catalogue(path=SOURCE, require_original=True):
    if require_original and git_blob_sha(path) != SOURCE_BLOB:
        raise ValueError("Source catalogue does not match the original Git blob")
    movies, ids = [], set()
    audit = {"rows": 0, "empty_genres": 0, "missing_overview": 0,
             "genre_list_mismatch": 0, "missing_title": 0}
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"", "title", "overview", "genre_ids", *GENRES}.issubset(reader.fieldnames or []):
            raise ValueError("Missing catalogue columns")
        for row in reader:
            audit["rows"] += 1
            row_id = row[""].strip()
            if not row_id or row_id in ids:
                raise ValueError("Missing or duplicate source row identifier")
            ids.add(row_id)
            title = row["title"].strip()
            flags = {g: row[g].strip() for g in GENRES}
            if any(v not in {"0", "1"} for v in flags.values()):
                raise ValueError(f"Invalid genre flag for row {row_id}")
            labels = frozenset(g for g, value in flags.items() if value == "1")
            try:
                original = ast.literal_eval(row["genre_ids"])
                if not isinstance(original, list) or set(original) != labels:
                    audit["genre_list_mismatch"] += 1
            except (ValueError, SyntaxError, TypeError):
                audit["genre_list_mismatch"] += 1
            audit["missing_overview"] += not bool(row["overview"].strip())
            audit["empty_genres"] += not bool(labels)
            audit["missing_title"] += not bool(title)
            if title and labels:
                movies.append(Movie(row_id, title, labels, row["overview"].strip()))
    if not movies:
        raise ValueError("No usable movie records")
    audit["eligible_movies"] = len(movies)
    audit["duplicate_title_rows"] = len(movies) - len({m.title.casefold() for m in movies})
    return movies, audit
