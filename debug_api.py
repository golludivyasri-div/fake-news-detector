# debug_api.py
from api.news_api import NewsAPIVerifier
from config import TRUSTED_SOURCES

ver = NewsAPIVerifier()

q = "India election results"
print("\n--- SEARCH_RECENT_NEWS ---")
recent = ver.search_recent_news(q, use_cache=False)
print("recent.count:", recent['count'])
for i, a in enumerate(recent.get('articles', []), 1):
    print(f"{i}. {a.get('source',{}).get('name')} - {a.get('title')}")

print("\n--- CHECK_TRUSTED_SOURCES ---")
trusted = ver.check_trusted_sources(q, use_cache=False)
print("trusted.count:", trusted['count'])
print("trusted.sources:", trusted.get('sources'))

print("\n--- CALC SCORE STEPS ---")
score_recent = min(recent['count'] * 0.05, 0.3) if recent['count'] > 0 else 0.0
score_trusted = min(trusted['count'] * 0.15, 0.5) if trusted['count'] > 0 else 0.0
bonus = 0.2 if (recent['count'] > 0 and trusted['count'] > 0) else 0.0
print(f"recent_score: {score_recent:.2f}, trusted_score: {score_trusted:.2f}, bonus: {bonus:.2f}")
print("calculated total:", min(score_recent + score_trusted + bonus, 1.0))
print("\nTRUSTED_SOURCES (config):", TRUSTED_SOURCES)
