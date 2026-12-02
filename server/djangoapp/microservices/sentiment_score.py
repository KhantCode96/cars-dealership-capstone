from functools import lru_cache
from pathlib import Path

from nltk.sentiment import SentimentIntensityAnalyzer


@lru_cache
def analyzer():
    lexicon = Path(__file__).resolve().parent / "sentiment" / "vader_lexicon.zip"
    return SentimentIntensityAnalyzer(f"file:{lexicon.as_posix()}/vader_lexicon/vader_lexicon.txt")


def classify(text):
    score = analyzer().polarity_scores(text)["compound"]
    if score >= 0.05:
        return "positive"
    if score <= -0.05:
        return "negative"
    return "neutral"
