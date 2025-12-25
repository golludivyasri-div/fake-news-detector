
import os
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from utils.data_loader import load_dataset, split_data
from utils.preprocessing import TextPreprocessor
from config import MODEL_PATH, VECTORIZER_PATH

class FakeNewsClassifier:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1,2))
        self.model = LogisticRegression(max_iter=1000, random_state=42)

    def train(self, X_train, y_train):
        print("\n" + "="*60)
        print("🚀 TRAINING ML MODEL")
        print("="*60)

        print("\n[1/3] Cleaning text...")
        X_clean = X_train.apply(self.preprocessor.clean_text)

        print("[2/3] Vectorizing (TF-IDF)...")
        X_tfidf = self.vectorizer.fit_transform(X_clean)
        print(f"      Matrix shape: {X_tfidf.shape}")

        print("[3/3] Training Logistic Regression...")
        self.model.fit(X_tfidf, y_train)
        print("✓ Training complete!")

    def evaluate(self, X_test, y_test):
        print("\n" + "="*60)
        print("📊 EVALUATING MODEL")
        print("="*60)

        X_clean = X_test.apply(self.preprocessor.clean_text)
        X_tfidf = self.vectorizer.transform(X_clean)
        y_pred = self.model.predict(X_tfidf)

        acc = accuracy_score(y_test, y_pred)
        print(f"\n✓ Accuracy: {acc:.4f} ({acc*100:.2f}%)")
        print("\nDetailed Report:")
        print(classification_report(y_test, y_pred, target_names=['Real', 'Fake']))
        self._plot_confusion_matrix(y_test, y_pred)
        return acc

    def _plot_confusion_matrix(self, y_test, y_pred):
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=['Real', 'Fake'],
                    yticklabels=['Real', 'Fake'])
        plt.title('Confusion Matrix')
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        os.makedirs('models', exist_ok=True)
        plt.savefig('models/confusion_matrix.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✓ Confusion matrix saved to models/confusion_matrix.png")

    def predict(self, text):
        text_clean = self.preprocessor.clean_text(text)
        text_tfidf = self.vectorizer.transform([text_clean])
        pred = self.model.predict(text_tfidf)[0]
        proba = self.model.predict_proba(text_tfidf)[0] if hasattr(self.model, "predict_proba") else None
        return {
            'label': 'FAKE' if pred == 1 else 'REAL',
            'confidence': float(max(proba)) if proba is not None else 0.0,
            'fake_prob': float(proba[1]) if proba is not None else None,
            'real_prob': float(proba[0]) if proba is not None else None
        }

    def save(self):
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.vectorizer, VECTORIZER_PATH)
        print(f"\n✓ Model saved: {MODEL_PATH}")
        print(f"✓ Vectorizer saved: {VECTORIZER_PATH}")

    def load(self):
        self.model = joblib.load(MODEL_PATH)
        self.vectorizer = joblib.load(VECTORIZER_PATH)
        print("✓ Model loaded successfully")

def main():
    print("\n" + "="*60)
    print("🎯 FAKE NEWS DETECTOR - TRAINING PIPELINE")
    print("="*60)

    df = load_dataset('data/news.csv')
    X_train, X_test, y_train, y_test = split_data(df)

    classifier = FakeNewsClassifier()
    classifier.train(X_train, y_train)
    classifier.evaluate(X_test, y_test)
    classifier.save()

    # Demo predictions
    print("\n" + "="*60)
    print("🧪 DEMO PREDICTIONS")
    print("="*60)
    tests = [
        "Scientists discover breakthrough cancer treatment using AI",
        "BREAKING: Aliens land in Mumbai, government confirms",
        "Stock market hits record high amid economic growth"
    ]
    for i, text in enumerate(tests, 1):
        result = classifier.predict(text)
        print(f"\n{i}. {text[:60]}...")
        print(f"   → {result['label']} ({result['confidence']:.1%} confident)" if result['confidence'] else f"   → {result['label']} (no prob available)")

if __name__ == "__main__":
    main()
