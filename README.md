# 🔍 Fake News Detection System

AI-powered hybrid system combining Machine Learning + Real-time APIs for news verification.

## Setup
1. Clone repo
2. Create venv and activate
3. pip install -r requirements.txt
4. Create .env with NEWS_API_KEY and GOOGLE_FC_API_KEY
5. Download NLTK data:
   python -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('punkt')"

## Train
python train_model.py

## Run Web App
streamlit run app.py

## Notes
- Keep .env out of git.
- NewsAPI and Google Fact Check have quotas. Use the cache folder for demo stability.
