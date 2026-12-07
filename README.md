# Movie Recommendation System Using Content and Genre

A person who enjoyed a particular film may want another film with similar themes, or may simply be looking for something within a particular combination of genres. A catalogue containing titles, genres and plot descriptions makes both kinds of search possible without collecting personal information about viewers.

This project builds a content-based recommendation system from a catalogue of 9,400 movie records. It uses genre overlap to find films that match a user's selected interests. When a title is supplied, the system also compares plot descriptions to help distinguish films with identical genre scores. A separate experiment examines whether relationships between genres can predict missing genre labels.

## The movie catalogue

The original input is [movies_genre.csv](movies_genre.csv), which contains a source row identifier, a title, an overview, a list of genre names and 18 binary genre columns. A binary genre column has a value of 1 when a film belongs to that genre and 0 otherwise.

For example, The Godfather is labelled Crime and Drama. Spider-Man: Across the Spider-Verse has the labels Action, Adventure, Animation and Science Fiction.

The catalogue is checked against its original Git blob fingerprint before analysis. Genre flags are validated and compared with the corresponding list of genre names.

| Catalogue check | Result |
| --- | ---: |
| Original rows | 9,400 |
| Rows with no genres | 4 |
| Rows with no overview | 2 |
| Rows with no title | 0 |
| Genre list and flag disagreements | 0 |
| Eligible records | 9,396 |

There are also 293 additional occurrences of titles already present elsewhere in the eligible catalogue. Films with the same title may be different works, so title alone is not used as a unique identifier. The source row ID resolves ambiguous title searches.

The upstream publisher and redistribution licence of the existing CSV have not been independently established. The source fingerprint and experimental records are in [verification notes](docs/verification.md).

## Finding similar films

### Genre overlap

Each film is represented by its set of genre labels. The system compares a candidate's set with the genres supplied by the reader using Jaccard similarity: the number of shared genres divided by the total number of distinct genres in the two sets.

For example, a film labelled Crime and Drama scores 1.0 against a request for Crime and Drama. A film labelled Crime, Drama and Action scores 2/3 because it shares two of the three genres. A film with no overlapping genres is excluded.

This approach has the benefit of being easy to explain. Every recommendation includes the genres that led to the match. It also has an important weakness: many films can have exactly the same genre combination.

### Plot descriptions

For title-based searches, the plot description provides a secondary ranking signal. The system converts each overview into a sparse vector of weighted words using term frequency and inverse document frequency (TF-IDF).

Term frequency gives weight to words that occur repeatedly within a description. Inverse document frequency reduces the influence of words that appear across many descriptions. The cosine similarity between two vectors then measures how closely their weighted vocabulary overlaps.

Genre similarity remains the primary ranking criterion. Plot similarity only orders films with equal genre scores. If both measures are equal, titles and source IDs provide a deterministic ordering. A film without an overview can still be retrieved by genre.

For a title search using The Godfather, the verified implementation returns The Godfather Part II first. Both films have the same Crime and Drama labels, and their plot similarity is 0.381. Other films may have exactly the same genre score, but the plot comparison helps distinguish them. This example demonstrates the ranking behaviour rather than proving that viewers prefer its results.

This is a lexical comparison rather than a language model. It cannot reliably recognise paraphrases, subtle themes or equivalent expressions that use different words.

## A separate experiment: predicting missing genres

Genres often occur together. The original project's association-rule approach explored these relationships. The current experiment asks a more focused question: if we hide one genre from a film with several labels, can the remaining labels help predict it?

Films are divided into training and test sets using a stable hash of their normalised titles. All records with the same normalised title stay in the same set. This avoids learning from one record of a title and testing against another record with that title.

The training catalogue contains 7,607 films. Of the 1,789 test records, 1,487 have at least two genres. Each genre is hidden in turn, producing 4,283 test queries.

Two methods are compared:

- **Genre popularity:** Rank the missing genre candidates by how often they occur in the training catalogue.
- **Genre co-occurrence:** Estimate how often a candidate genre occurs alongside each known genre, using a small smoothing adjustment for uncommon combinations.

Neither method is allowed to predict a genre that was already supplied.

![Top-one and top-three genre prediction results for the popularity and co-occurrence methods](docs/genre-evaluation.svg)

| Method | Top 1 accuracy | Top 3 accuracy | Mean reciprocal rank |
| --- | ---: | ---: | ---: |
| Popularity | 22.06% | 48.77% | 0.4138 |
| Co-occurrence | 38.87% | 69.34% | 0.5772 |

Top-one accuracy measures how frequently the hidden genre is ranked first. Top-three accuracy counts a correct prediction anywhere within the first three positions. Mean reciprocal rank gives greater weight to predictions appearing closer to the top.

The co-occurrence model improves top-three retrieval by 20.57 percentage points compared with genre popularity. This indicates that relationships between genre labels are useful for predicting missing metadata in this catalogue.

It is not an evaluation of whether someone would enjoy the recommended films. The co-occurrence experiment is separate from the genre-and-plot ranking system. There are no viewing histories, ratings or human relevance judgements in the input, so the experiment cannot establish recommendation accuracy or viewer satisfaction.

## Running the project

The current implementation uses only the Python standard library. Python 3.12 was used for the recorded experiment. Run the commands from the repository root:

```bash
python -m unittest -v test_recommender
python evaluate.py
python recommend.py --title "The Godfather" --limit 5
python recommend.py --genres Crime Drama --limit 5
```

If a title matches more than one record, the command reports the matching source IDs. Use an ID to select the intended film:

```bash
python recommend.py --id 0 --limit 5
```

The recommendation output includes the title, source row ID, genre overlap score and shared genres. Title-based searches also report plot similarity when the selected film has an overview. Records with the same normalised title as the selected film are excluded to avoid recommending the title back to the reader.

The evaluation command saves a catalogue audit, held-out metrics and a title-based example to `results/summary.json`. The [verification workflow](.github/workflows/recommender.yml) runs the tests, evaluation and an example genre query.

## Repository structure

| Path | Purpose |
| --- | --- |
| `catalogue.py` | Reads and validates the original CSV. |
| `recommend.py` | Genre and title search, scoring and command-line interface. |
| `text_similarity.py` | Tokenisation, TF-IDF and cosine similarity. |
| `evaluate.py` | Held-out genre completion experiment and example recommendations. |
| `test_recommender.py` | Tests for catalogue validation, ranking, ambiguous titles and evaluation separation. |
| `docs/` | Experimental chart and verification record. |
| `Movie Recommendation System.py` | Original genre association and classification script, retained for reference. |

## Limitations

The catalogue does not include release years, stable external film identifiers, ratings, user interactions or availability on streaming services. Genre descriptions are broad and plots vary in detail and language. The recommendation results therefore depend on the quality and coverage of the existing metadata.

An independent assessment of recommendations would require human relevance judgements or a dataset with real user interactions. A useful next experiment would compare genre-only ranking with plot-aware ranking against such judgements and examine whether the additional signal improves the relevance and diversity of the recommendations.
