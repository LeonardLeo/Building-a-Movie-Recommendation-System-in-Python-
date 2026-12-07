# Movie Recommendation System

I wanted to find films with similar genres and storylines without relying on viewing histories or user ratings. I started with a catalogue of 9,400 films and built two ways to search it: by a film you already know or by a combination of genres.

## Find a film

Run the local application with Python 3.12:

```bash
python discovery.py
```

Open http://127.0.0.1:8765 in your browser. Search for a title or select your preferred genres. Each recommendation shows the matching genres, genre overlap score and, where applicable, plot similarity. You can use any result as the starting point for another search.

The application does not need an external API or collect viewing histories. It runs on your own computer using the CSV in this repository.

## How films are ranked

I use Jaccard similarity for genre matching. A film with Crime and Drama scores 1 against a search for those two genres. A film with Crime, Drama and Action scores 2/3. Films with no shared genres are excluded.

Many films have the same genre combination, so for title searches I also compare their plot descriptions. TF-IDF gives less weight to words that occur frequently throughout the catalogue, and cosine similarity compares the resulting vectors. Plot similarity breaks ties in the genre score rather than overriding it.

Searching for The Godfather returns The Godfather Part II first. Both have Crime and Drama labels, and their plot similarity is 0.381. The scores measure similarities in the available metadata, not the likelihood that someone will enjoy a film.

## Predicting missing genres

I also tested whether the genres already assigned to a film can help predict a missing one. This is a separate experiment from recommending films.

I split the catalogue by a stable hash of the normalised title, keeping records with the same title together. There are 7,607 training records and 1,789 test records. Of those test films, 1,487 have multiple genres. Hiding each of their labels in turn produces 4,283 test queries.

![Genre prediction results](docs/genre-evaluation.svg)

| Method | Top 1 accuracy | Top 3 accuracy | Mean reciprocal rank |
| --- | ---: | ---: | ---: |
| Genre popularity | 22.06% | 48.77% | 0.4138 |
| Genre co-occurrence | 38.87% | 69.34% | 0.5772 |

The co-occurrence method ranks the hidden genre in its top three predictions for 69.34% of the queries, compared with 48.77% for popularity alone. Genre combinations are useful for recovering missing labels, but this experiment does not measure the relevance of film recommendations.

## Catalogue

The [source CSV](movies_genre.csv) contains titles, plot descriptions and 18 genre fields. Four records have no genres, leaving 9,396 films available for recommendation. Two source records have no plot description. There are also 293 repeated title occurrences among the eligible records, so the application uses source row IDs to distinguish films with identical names.

I check the file fingerprint, validate the genre flags and compare them with the original genre lists. No disagreements were found. The original publisher and redistribution terms have not been independently established.

The catalogue has no release years, viewer ratings, streaming availability or viewing histories. Plot matching is based on word overlap and cannot reliably recognise equivalent themes expressed in different language.

## Command-line use and tests

The application, analysis and command-line recommender use the Python standard library.

```bash
python -m unittest -v test_recommender test_discovery
python evaluate.py
python recommend.py --title "The Godfather" --limit 5
python recommend.py --genres Crime Drama --limit 5
```

If a title is ambiguous, use its source row ID with `--id`. The evaluation saves the catalogue audit, genre prediction results and example recommendations to `results/summary.json`.

The [verification workflow](.github/workflows/recommender.yml) runs the unit tests, original-data evaluation and desktop and mobile browser checks. The [verification notes](docs/verification.md) describe the source fingerprint and original experiment.
