# Verification

Original source commit: `10fb71df3619dec35197581d7fea2f282b06a2ce`. Original CSV: `movies_genre.csv`, Git blob `9d463f8d85d8e38648b150eb2b40592509f9a096`.

The [first full Python run](https://github.com/LeonardLeo/Building-a-Movie-Recommendation-System-in-Python-/actions/runs/47718979168) passed seven tests, loaded the fingerprint-verified source, evaluated genre completion and executed the genre recommendation command. [Generated summary](https://github.com/LeonardLeo/Building-a-Movie-Recommendation-System-in-Python-/actions/runs/47718979168/artifacts/16015289989).

The source had 9,400 rows, four empty genre sets, two missing overviews, no missing titles and no disagreement between genre lists and binary flags. 9,396 rows were eligible; 293 rows were additional occurrences of case-insensitively repeated titles. These are not automatically identical films.

The held-out experiment groups records by normalised title using a stable SHA-256 split. Training contains 7,607 eligible records; the test catalogue contains 1,789, including 1,487 multi-genre records. Each genre is masked in turn, yielding 4,283 queries.

| Method | Top 1 | Top 3 | MRR |
| --- | ---: | ---: | ---: |
| Training genre popularity | 22.06% | 48.77% | 0.4138 |
| Smoothed genre co-occurrence | 38.87% | 69.34% | 0.5772 |

These are metadata completion metrics. There is no independent user interaction or relevance ground truth. The [subsequent plot-aware verification run](https://github.com/LeonardLeo/Building-a-Movie-Recommendation-System-in-Python-/actions/runs/47719228817) passed all eight tests and repeated the full original-data experiment. The title-based query for The Godfather ranked The Godfather Part II first, with genre overlap 1.0 and plot cosine similarity 0.3808. This is an illustrative output, not an independent relevance assessment.

The historical script uses genre association analysis and fixed combinations, including mismatched filtering in the family-animation list. The current implementation uses explicit genre labels and dynamic queries. No upstream publisher or redistribution licence has been verified; the existing source CSV was not duplicated or expanded.
