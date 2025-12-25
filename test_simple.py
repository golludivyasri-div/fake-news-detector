from utils.verifier import HybridVerifier

verifier = HybridVerifier()

# Simple article - no complex queries
article = """
India economy shows positive growth.
Market confidence remains strong.
Business indicators look favorable.
"""

result = verifier.verify(article)
print(f"\nArticles Found: {result['news_api']['articles']}")
print(f"API Score: {result['news_api']['score']:.2f}")
print(f"Model: {result['ml']['label']}")
