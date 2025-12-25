# ULTIMATE_DIAGNOSTIC.py
"""
This will identify the EXACT problem with your News API
"""

print("="*70)
print("🔬 ULTIMATE API DIAGNOSTIC")
print("="*70)

import os
import json
from newsapi import NewsApiClient
from config import NEWS_API_KEY

print(f"\n1. API Key Check")
print("-"*70)
print(f"   API Key: {NEWS_API_KEY[:15]}...{NEWS_API_KEY[-5:]}")
print(f"   Length: {len(NEWS_API_KEY)} chars (should be 32)")

api = NewsApiClient(api_key=NEWS_API_KEY)

# Test 1: Simplest possible query
print(f"\n2. Test: Get ANY article from India")
print("-"*70)

try:
    response = api.get_top_headlines(
        country='in',
        page_size=3
    )

    if response.get('status') == 'ok':
        articles = response.get('articles', [])
        print(f"   ✓ SUCCESS: {len(articles)} headlines found")

        if articles:
            print(f"   Sample: {articles[0]['title'][:50]}...")
    else:
        print(f"   ❌ ERROR: {response}")

except Exception as e:
    print(f"   ❌ EXCEPTION: {e}")

# Test 2: Search for "India" (most basic)
print(f"\n3. Test: Search 'India'")
print("-"*70)

try:
    response = api.get_everything(
        q='India',
        language='en',
        page_size=3,
        sort_by='publishedAt'
    )

    if response.get('status') == 'ok':
        articles = response.get('articles', [])
        print(f"   ✓ SUCCESS: {len(articles)} articles found")

        if articles:
            print(f"   Sample: {articles[0]['title'][:50]}...")
        else:
            print(f"   ⚠️ 0 articles for 'India' - unusual!")
    else:
        print(f"   ❌ ERROR: {response}")

except Exception as e:
    print(f"   ❌ EXCEPTION: {e}")

# Test 3: Check cache folder
print(f"\n4. Cache Check")
print("-"*70)

if os.path.exists('cache'):
    cache_files = os.listdir('cache')
    print(f"   Cache folder exists with {len(cache_files)} files")

    if cache_files:
        print(f"   ⚠️ Cache not empty! Files: {cache_files[:3]}...")
        print(f"   This could return old empty results")
        print(f"   Solution: Delete cache folder")
    else:
        print(f"   ✓ Cache folder empty")
else:
    print(f"   ✓ No cache folder")

# Test 4: Your actual query method
print(f"\n5. Test: Your actual search method")
print("-"*70)

try:
    from api.news_api import NewsAPIVerifier

    verifier = NewsAPIVerifier()

    # Test with simple query
    result = verifier.search_recent_news("India economy", days=30, use_cache=False)

    print(f"   Query: 'India economy'")
    print(f"   Results: {result['count']} articles")

    if result['count'] == 0:
        print(f"   ❌ Even simple query fails in your code!")
        print(f"   Possible issues:")
        print(f"     - API key restrictions")
        print(f"     - Method has bugs")
        print(f"     - Date range issues")
    else:
        print(f"   ✓ Your code works!")

except Exception as e:
    print(f"   ❌ ERROR in your code: {e}")

# Test 5: Direct API call with same parameters
print(f"\n6. Test: Direct API call (bypass your code)")
print("-"*70)

from datetime import datetime, timedelta

try:
    # Same parameters as your code
    to_date = datetime.now()
    from_date = to_date - timedelta(days=30)

    response = api.get_everything(
        q='India economy',
        language='en',
        from_param=from_date.strftime('%Y-%m-%d'),
        to=to_date.strftime('%Y-%m-%d'),
        sort_by='relevancy',
        page_size=10
    )

    if response.get('status') == 'ok':
        articles = response.get('articles', [])
        print(f"   ✓ Direct API: {len(articles)} articles")

        if articles:
            print(f"   This proves API works!")
            print(f"   Problem is in your NewsAPIVerifier code")
        else:
            print(f"   Even direct API returns 0")
            print(f"   Issue: API key restrictions or account limit")
    else:
        print(f"   ❌ Direct API error: {response}")

except Exception as e:
    print(f"   ❌ Direct API exception: {e}")

# Test 6: Check API account info
print(f"\n7. API Account Info")
print("-"*70)

try:
    # Try to get account info (this might not work with free tier)
    response = api.get_sources()

    if response.get('status') == 'ok':
        sources = response.get('sources', [])
        print(f"   ✓ API account active ({len(sources)} sources available)")
    else:
        print(f"   Account status unclear: {response}")

except Exception as e:
    print(f"   Account check failed: {e}")

# Summary
print(f"\n" + "="*70)
print("DIAGNOSIS SUMMARY")
print("="*70)

print("""
POSSIBLE ISSUES & SOLUTIONS:

Issue 1: API Key Invalid/Expired
---------------------------------
Symptoms: All tests fail
Solution: 
  1. Go to https://newsapi.org/account
  2. Generate new API key
  3. Update config.py

Issue 2: API Key Restrictions
------------------------------
Symptoms: Headlines work, search fails
Solution:
  1. Check API key restrictions in dashboard
  2. Remove domain/IP restrictions
  3. Ensure "Everything" endpoint enabled

Issue 3: Cache Not Cleared
---------------------------
Symptoms: get_everything works but your code returns 0
Solution:
  1. Delete cache folder completely
  2. Run: rmdir /s cache (Windows) or rm -rf cache (Linux)

Issue 4: Account Suspended/Limited
-----------------------------------
Symptoms: Some tests work, others don't
Solution:
  1. Check https://newsapi.org/account
  2. Verify usage under limits
  3. Check for any warnings/suspensions

Issue 5: Your Code Has Bugs
----------------------------
Symptoms: Direct API works, your verifier doesn't
Solution:
  1. Fix bugs in api/news_api.py
  2. Check date formatting
  3. Verify parameter passing

RUN THIS SCRIPT TO SEE WHICH ISSUE YOU HAVE!
""")

print("="*70)
