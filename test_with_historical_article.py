# test_with_historical_article.py
"""
Quick test to verify your News API works.
Uses a guaranteed historical event from 2024.
"""

from utils.verifier import HybridVerifier

print("="*70)
print("🧪 TESTING WITH HISTORICAL ARTICLE (2024)")
print("="*70)

verifier = HybridVerifier()

# Historical event - GUARANTEED to exist in News API
article = """
India conducted general elections in 2024 with over 900 million eligible voters.
The Election Commission of India organized voting across seven phases.
This was widely described as the world's largest democratic exercise.
Major political parties campaigned extensively across the country.
"""

print("\nArticle being tested:")
print("-"*70)
print(article.strip())
print("-"*70)

print("\n🔍 Starting verification...\n")

result = verifier.verify(article)

print("\n" + "="*70)
print("📊 RESULTS")
print("="*70)
print(f"Verdict: {result['verdict']}")
print(f"Confidence: {result['confidence']:.1%}")
print(f"\nBreakdown:")
print(f"  ML Prediction: {result['ml']['label']}")
print(f"  ML Confidence: {result['ml']['confidence']:.1%}")
print(f"  News API Score: {result['news_api']['score']:.2f}")
print(f"  Articles Found: {result['news_api']['articles']}")
print(f"  Trusted Sources: {len(result['news_api']['trusted'])}")
print(f"  Fact Checks: {result['fact_check']['found']}")

print("\n" + "="*70)
print("DIAGNOSIS")
print("="*70)

if result['news_api']['articles'] > 0:
    print("✓ SUCCESS! Your News API is working!")
    print(f"\nFound {result['news_api']['articles']} articles for 'India elections 2024'")
    print("\nThis means:")
    print("  ✓ API key is valid")
    print("  ✓ Not rate limited")
    print("  ✓ Network connection OK")
    print("\nYour original problem:")
    print("  ❌ Query 'Q3 2025' too recent/specific")
    print("  ❌ Numbers '7.2%' removed by preprocessing")
    print("  ❌ Query too vague after cleaning")
    print("\nNext steps:")
    print("  1. Fix preprocessing.py (line 51)")
    print("  2. Retrain model")
    print("  3. Test again")
else:
    print("❌ API returned 0 articles even for historical event!")
    print("\nPossible issues:")
    print("  1. Rate limit exceeded (>100 requests today)")
    print("  2. API key expired/invalid")
    print("  3. Network connectivity issue")
    print("\nNext steps:")
    print("  1. Check https://newsapi.org/account")
    print("  2. Verify daily usage < 100 requests")
    print("  3. Try again in 24 hours if rate limited")
    print("  4. Generate new API key if needed")

print("="*70)
