"""Lightweight plot-description similarity; no external model required."""
import math
import re
from collections import Counter

STOP_WORDS = set("a an and are as at be been but by for from had has have he her his i in is it its of on or she that the their them they this to was were when which who will with you".split())


def tokens(text):
    return Counter(word for word in re.findall(r"[^\W\d_]+", text.casefold())
                   if len(word) > 1 and word not in STOP_WORDS)


def text_scores(query, documents):
    """Return cosine similarities using catalogue-wide inverse document frequency."""
    documents = [tokens(text) for text in documents]
    frequency = Counter()
    for document in documents:
        frequency.update(document.keys())
    n = len(documents)

    def vector(counts):
        return {word: (1 + math.log(count)) * (1 + math.log((n + 1) /
                (frequency[word] + 1))) for word, count in counts.items()}

    def norm(v):
        return math.sqrt(sum(value * value for value in v.values()))

    query_vector = vector(tokens(query))
    query_norm = norm(query_vector)
    scores = []
    for document in documents:
        v = vector(document)
        denominator = query_norm * norm(v)
        dot = sum(weight * v.get(word, 0) for word, weight in query_vector.items())
        scores.append(dot / denominator if denominator else 0.0)
    return scores
