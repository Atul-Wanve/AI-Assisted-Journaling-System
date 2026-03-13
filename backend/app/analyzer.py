from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re


_analyzer = SentimentIntensityAnalyzer()


def analyze_mood(text: str) -> dict:
    """Analyze text and return a mood label and score.

    This is a lightweight proxy for an AI sentiment/emotion analysis layer.
    It can be replaced with a call to an actual AI model (OpenAI, Hugging Face) if credentials are available.
    """

    scores = _analyzer.polarity_scores(text)
    compound = scores.get("compound", 0.0)

    if compound >= 0.05:
        label = "positive"
    elif compound <= -0.05:
        label = "negative"
    else:
        label = "neutral"

    return {"mood_label": label, "mood_score": str(compound)}


def analyze_text(text: str) -> dict:
    """Analyze text and return emotion, keywords, and summary.
    
    This provides the required format for the /api/journal/analyze endpoint.
    """
    # Get sentiment analysis
    scores = _analyzer.polarity_scores(text)
    compound = scores.get("compound", 0.0)

    if compound >= 0.05:
        emotion = "positive"
    elif compound <= -0.05:
        emotion = "negative"
    else:
        emotion = "neutral"

    # Extract keywords (simple approach - could be enhanced with NLP)
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    common_words = ['the', 'and', 'or', 'but', 'for', 'nor', 'yet', 'so', 'a', 'an', 'i', 'you', 'we', 'they', 'it', 'this', 'that', 'these', 'those']
    keywords = list(set([word for word in words if word not in common_words]))[:5]
    
    # Generate summary
    if emotion == "positive":
        summary = f"User experienced {emotion} emotions during their session"
    elif emotion == "negative":
        summary = f"User experienced {emotion} emotions during their session"
    else:
        summary = f"User experienced {emotion} emotions during their session"

    return {
        "emotion": emotion,
        "keywords": keywords,
        "summary": summary
    }
