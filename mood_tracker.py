from transformers import pipeline

# Load sentiment analysis pipeline (defaults to distilBERT)
sentiment_pipeline = pipeline("sentiment-analysis")

def analyze_mood(text):
    result = sentiment_pipeline(text)[0]
    label = result['label']
    score = result['score']
    return label.upper(), score
