# Movie Recommendation System Using Content and Genre

I first worked on this project in July 2023, using association rules to find genres that frequently appeared together. The original Python script grouped films by these combinations. I've since added a recommendation engine that also compares plot descriptions, along with a browser interface for searching the catalogue.

## Film recommendations

There are 9,396 films to choose from. You can start with a film you've seen or select the genres you're interested in.

### Search by film

![Film recommendations based on The Godfather](docs/screenshots/desktop_title.jpg)

The example above uses The Godfather. The Godfather Part II comes first because the two films share the same genres (Crime and Drama) and have similar plot descriptions.

Other films with those genres can have very different stories. I use TF-IDF and cosine similarity to compare the descriptions and decide which film should appear first when the genre scores are equal.

### Search by genre

![Films classified under Crime and Drama](docs/screenshots/desktop_genre.jpg)

For a genre search, I use Jaccard similarity. Selecting Crime and Drama gives a film with those exact two labels a score of 1. A film labelled Crime, Drama and Action scores 0.667 because it shares two of the three distinct genres.

Films with no matching genres are left out of the results. You can also select a film from the list and search for similar ones.

### Mobile

<p align="center">
  <img src="docs/screenshots/mobile_title.jpg" alt="Film title search on mobile" width="290" />
  <img src="docs/screenshots/mobile_genre.jpg" alt="Genre search on mobile" width="290" />
</p>

## Genre association experiment

The original work with association rules led me to look at whether a film's genre labels could be used to predict another genre.

For the experiment, I used 7,607 films to learn which genres occur together and held back 1,789 films for testing. Of the test films, 1,487 have more than one genre. I removed one genre at a time from each of those films and tried to predict it using the remaining labels. This gave me 4,283 predictions to check.

I compared two methods. The first ranks genres by how common they are in the training data. The second takes into account how often each genre appears alongside the film's remaining genres.

![Genre prediction accuracy](docs/genre-evaluation.svg)

| Method | Top 1 accuracy | Top 3 accuracy | Mean reciprocal rank |
| --- | ---: | ---: | ---: |
| Genre popularity | 22.06% | 48.77% | 0.4138 |
| Genre co-occurrence | 38.87% | 69.34% | 0.5772 |

The second method placed the missing genre among its first three predictions 69.34% of the time. That's an improvement of 20.57 percentage points over ranking genres by popularity alone.

This experiment tests genre prediction. I would need viewer feedback or viewing histories to evaluate the quality of the actual film recommendations.

## Dataset

I used the [movies_genre.csv](movies_genre.csv) file, which contains 9,400 titles and their plot descriptions, along with 18 genre columns. I excluded four records without genre labels. Two records in the original file have no plot description.

Some films share a title, so the application uses the row ID to distinguish them. Records with the same normalised title are kept together when splitting the data for the genre experiment.

The catalogue does not contain release years, viewer ratings or streaming availability. Its original publisher and redistribution terms have not been confirmed.

## Running the application

From the project directory:

```bash
python discovery.py
```

Visit http://127.0.0.1:8765. The application runs locally with the Python standard library and does not require an API key.

You can also use the recommender from the terminal:

```bash
python recommend.py --title "The Godfather" --limit 5
python recommend.py --genres Crime Drama --limit 5
```

Use `--id` if more than one film has the same title.

To repeat the genre experiment and run the tests:

```bash
python evaluate.py
python -m unittest -v test_recommender test_discovery
```

The evaluation saves its results in `results/summary.json`. All 12 tests and the desktop and mobile browser checks passed in the [automated test run](https://github.com/LeonardLeo/Movie-Recommendation-System-Using-Content-and-Genre/actions/runs/47907532576).
