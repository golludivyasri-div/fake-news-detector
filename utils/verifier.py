# utils/verifier.py
from train_model import FakeNewsClassifier
from api.news_api import NewsAPIVerifier
from api.factcheck_api import FactCheckAPI
from utils.preprocessing import TextPreprocessor

class HybridVerifier:
    def __init__(self):
        print("🔧 Loading ML model...")
        self.ml_model = FakeNewsClassifier()
        self.ml_model.load()
        self.news_api = NewsAPIVerifier()
        self.fact_api = FactCheckAPI()
        self.preprocessor = TextPreprocessor()
        print("✓ Hybrid system ready!\n")

    def verify(self, article_text):
        print("\n" + "="*70)
        print("🔍 HYBRID NEWS VERIFICATION")
        print("="*70)

        print("\n[1/3] 🤖 ML Model Analysis...")
        ml_result = self.ml_model.predict(article_text)
        print(f"      Prediction: {ml_result['label']}")
        print(f"      Confidence: {ml_result['confidence']:.1%}")

        search_query = self.preprocessor.extract_key_phrases(article_text, n=30)
        print(f"\n[2/3] 📰 Checking News Sources...")
        print(f"      Query: '{search_query[:50]}...'")

        news_credibility = self.news_api.calculate_credibility(search_query)
        news_data = self.news_api.search_recent_news(search_query)
        trusted_data = self.news_api.check_trusted_sources(search_query)

        print(f"      Found: {news_data['count']} articles")
        print(f"      Trusted sources: {trusted_data['count']}")
        print(f"      API Score: {news_credibility:.2f}")

        print(f"\n[3/3] ✅ Fact-Check Database...")
        fact_result = self.fact_api.search_claim(search_query)
        fact_score = self.fact_api.calculate_score(search_query)

        print(f"      Fact-checks found: {fact_result['count']}")
        if fact_result['found']:
            for fc in fact_result['results'][:2]:
                print(f"      - {fc['rating']} ({fc['source']})")

        final = self._combine_scores(ml_result, news_credibility, fact_score)

        print("\n" + "="*70)
        print(f"🎯 FINAL VERDICT: {final['verdict']}")
        print(f"💯 Confidence: {final['confidence']:.1%}")
        print("="*70)

        return {
            'verdict': final['verdict'],
            'confidence': final['confidence'],
            'ml': ml_result,
            'news_api': {
                'score': news_credibility,
                'articles': news_data['count'],
                'trusted': trusted_data['sources']
            },
            'fact_check': {
                'score': fact_score,
                'found': fact_result['count']
            }
        }

    def _combine_scores(self, ml_result, api_score, fact_score):
        if ml_result['label'] == 'FAKE':
            ml_score = -ml_result['confidence']
        else:
            ml_score = ml_result['confidence']
        weights = {'ml': 0.5, 'api': 0.3, 'fact': 0.2}
        combined = ml_score * weights['ml'] + api_score * weights['api'] + fact_score * weights['fact']
        verdict = 'REAL' if combined > 0 else 'FAKE'
        confidence = min(abs(combined), 1.0)
        return {'verdict': verdict, 'confidence': confidence}
