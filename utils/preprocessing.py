# utils/preprocessing.py
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer


def ensure_nltk_data():
    for pkg in ("wordnet", "omw-1.4", "stopwords", "punkt"):
        try:
            nltk.data.find(f"corpora/{pkg}")
        except LookupError:
            nltk.download(pkg, quiet=True)
ensure_nltk_data()

class TextPreprocessor:
    def __init__(self):
        # Ensure required NLTK resources are available
        try:
            self.stop_words = set(stopwords.words('english'))
        except LookupError:
            nltk.download('stopwords')
            self.stop_words = set(stopwords.words('english'))

        # Ensure wordnet is available for lemmatization
        try:
            nltk.data.find("corpora/wordnet")
        except LookupError:
            nltk.download('wordnet')

        # punkt used by some tokenizers; safe to ensure it exists
        try:
            nltk.data.find("tokenizers/punkt")
        except LookupError:
            nltk.download('punkt')

        self.lemmatizer = WordNetLemmatizer()

    def clean_text(self, text):
        """Clean and preprocess text. Returns cleaned string."""
        if not isinstance(text, str):
            return ""

        text = text.lower()
        # remove urls and html
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        text = re.sub(r'<.*?>', '', text)
        # keep letters and spaces
        text = re.sub(r'[^a-zA-Z0-9\s%$€£.]', ' ', text)  # ✓ Keeps numbers

        # collapse whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        words = text.split()
        # remove stopwords and short tokens, then lemmatize
        filtered = [
            self.lemmatizer.lemmatize(word)
            for word in words
            if word not in self.stop_words and len(word) > 2
        ]
        return ' '.join(filtered)

    def extract_key_phrases(self, text, n=50):
        """Extract up to n key phrases (currently returns first n cleaned words)."""
        if not isinstance(text, str):
            return ""
        # Clean text first!
        cleaned = self.clean_text(text)
        words = cleaned.split()[:n]
        return ' '.join(words)