# test_hybrid.py
from utils.verifier import HybridVerifier

verifier = HybridVerifier()

article = """
India's economy shows strong growth in Q3 2025.
The GDP increased by 7.2% according to government data released today.
Economists predict continued growth momentum in coming quarters.
"""

result = verifier.verify(article)
print(f"\n📊 Complete Results:")
print(f"  Verdict: {result['verdict']}")
print(f"  Confidence: {result['confidence']:.1%}")
print(f"  ML Confidence: {result['ml']['confidence']:.1%}")
print(f"  News API Score: {result['news_api']['score']:.2f}")
