"""
Review sentiment analysis using TextBlob.
Used on the dashboard side to show how customer reviews for the
currently-selected product are trending.
"""
from textblob import TextBlob


def analyze_review(text: str) -> dict:
    """Return polarity (-1..1), subjectivity (0..1) and a human label."""
    if not text or not text.strip():
        return {"polarity": 0.0, "subjectivity": 0.0, "label": "No input", "emoji": "‑"}

    blob = TextBlob(text)
    polarity = round(blob.sentiment.polarity, 3)
    subjectivity = round(blob.sentiment.subjectivity, 3)

    if polarity > 0.35:
        label, emoji = "Very Positive", "🤩"
    elif polarity > 0.05:
        label, emoji = "Positive", "🙂"
    elif polarity > -0.05:
        label, emoji = "Neutral", "😐"
    elif polarity > -0.35:
        label, emoji = "Negative", "🙁"
    else:
        label, emoji = "Very Negative", "😠"

    return {
        "polarity": polarity,
        "subjectivity": subjectivity,
        "label": label,
        "emoji": emoji,
    }


def batch_sentiment_score(reviews: list) -> float:
    """Average polarity across a list of review strings (used for demo seed reviews)."""
    if not reviews:
        return 0.0
    scores = [TextBlob(r).sentiment.polarity for r in reviews]
    return round(sum(scores) / len(scores), 3)
