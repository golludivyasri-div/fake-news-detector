# test_api.py
from api.news_api import NewsAPIVerifier

print("\n🔍 Testing News API...")
verifier = NewsAPIVerifier()
query = "India election results"
result = verifier.search_recent_news(query)
print(f"\nQuery: '{query}'")
print(f"✓ Found {result['count']} articles")
if result['articles']:
    print(f"\nTop article:")
    print(f"  Title: {result['articles'][0]['title']}")
    print(f"  Source: {result['articles'][0]['source']['name']}")
score = verifier.calculate_credibility(query)
print(f"\n✓ Credibility Score: {score:.2f}")
