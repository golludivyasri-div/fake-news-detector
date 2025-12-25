# config.py

NEWS_API_KEY = "f4536f76eab74c09b49b18a7b0c45a30"
GOOGLE_FC_API_KEY = "AIzaSyAbZQCHrtAGIt6u6AeAQYPcbNTXwM2cam0"

# API Endpoints - CORRECT URLS
NEWS_API_URL = "https://newsapi.org/v2/everything"
GOOGLE_FC_API_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"  # ✓ Correct!

# Trusted Sources
TRUSTED_SOURCES = [
    'bbc-news', 'reuters', 'cnn', 'the-guardian-uk',
    'the-times-of-india', 'the-hindu', 'indian-express',
    'google-news-in', 'al-jazeera-english'
]

# File paths
MODEL_PATH = 'models/fake_news_model.pkl'
VECTORIZER_PATH = 'models/vectorizer.pkl'
CACHE_DIR = 'cache'
