# Movie Recommendation System

The catalogue for this project contains film titles, genres and plot descriptions, but no viewer ratings or watch histories. I used the available fields to recommend films with similar content.

There are two ways to search: enter the name of a film or select one or more genres.

## Search by title

![Recommendations for The Godfather](docs/screenshots/desktop_title.jpg)

A search for The Godfather puts The Godfather Part II first. Both films are listed under Crime and Drama. Several other films have the same two genres, so I use their plot descriptions to decide the order in which they appear.

Each result shows the shared genres and similarity scores. Selecting "Find films like this" starts another search using that film.

[Mobile title search](docs/screenshots/mobile_title.jpg)

## Search by genre

![Recommendations for Crime and Drama](docs/screenshots/desktop_genre.jpg)

Selecting Crime and Drama brings up films such as 21, 25th Hour and A Bronx Tale. Films with both genres and no additional labels receive the highest genre score. Partial matches are included further down the ranking. Ties in a genre-only search are ordered by title.

[Mobile genre search](docs/screenshots/mobile_genre.jpg)

## Run the application

From the repository folder, run:

```bash
python discovery.py
```

Open http://127.0.0.1:8765 in your browser. The application uses the Python standard library and the local CSV. No API key is required.

## Recommendation method

I calculate genre similarity using the Jaccard index. For example, if you select Crime and Drama, a film listed under Crime, Drama and Action shares two of the three distinct genres, giving it a score of 0.667.

For title searches, I also use TF-IDF and cosine similarity to compare plot descriptions. Genre similarity determines the main ranking; plot similarity is used when two films have the same genre score. Films sharing the selected title are excluded from its recommendations.

## Missing genre prediction

I ran a separate experiment to see whether a film's existing genre labels could help predict a missing one. I kept records with the same normalised title together when splitting the catalogue into training and test sets.

The training set contains 7,607 films. Of the 1,789 test records, 1,487 have multiple genre labels. Hiding each label in turn gives 4,283 predictions to evaluate.

![Comparison of genre popularity and co-occurrence](docs/genre-evaluation.svg)

| Method | Top 1 accuracy | Top 3 accuracy | Mean reciprocal rank |
| --- | ---: | ---: | ---: |
| Genre popularity | 22.06% | 48.77% | 0.4138 |
| Genre co-occurrence | 38.87% | 69.34% | 0.5772 |

Using the relationships between genres improved top-three accuracy by 20.57 percentage points. This measures how well the method recovers missing genre labels, not how likely a viewer is to enjoy a recommended film.

## Data

The [catalogue](movies_genre.csv) contains 9,400 records and 18 genre categories. Four records have no genre labels and are excluded, leaving 9,396 films. Two source records have no plot description. The eligible records include 293 repeated title occurrences, so each film is identified by its source row ID.

The loader checks the file fingerprint and validates the genre columns against the supplied genre lists. No disagreements were found.

The source does not include release years, user ratings or streaming availability. Plot similarity is based on shared vocabulary. The original data provider and redistribution terms are unconfirmed.

## Command-line examples and tests

```bash
python recommend.py --title "The Godfather" --limit 5
python recommend.py --genres Crime Drama --limit 5
python evaluate.py
python -m unittest -v test_recommender test_discovery
```

Use `--id` when more than one record matches a title. The evaluation writes its results to `results/summary.json`.

All 12 tests and both desktop and mobile browser checks passed in [this workflow](https://github.com/LeonardLeo/Movie-Recommendation-System-Using-Content-and-Genre/actions/runs/47907532576). The screenshots above come from that run.
