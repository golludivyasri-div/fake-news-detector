import os
import json
import re
from datetime import datetime, timedelta
from newsapi import NewsApiClient
from config import NEWS_API_KEY, TRUSTED_SOURCES, CACHE_DIR
import hashlib

class NewsAPIVerifier:
    def __init__(self):  # FIX 1: __init__ (was _init_)
        if not NEWS_API_KEY:
            raise ValueError("NEWS_API_KEY not set in environment/.env")
        self.api = NewsApiClient(api_key=NEWS_API_KEY)
        self.trusted_sources = TRUSTED_SOURCES
        os.makedirs(CACHE_DIR, exist_ok=True)

    def _clean_query(self, text):
        cleaned = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        cleaned = ' '.join(cleaned.split())
        words = cleaned.split()[:10]
        return ' '.join(words)[:100].strip()

    def _cache_get(self, key):
        path = os.path.join(CACHE_DIR, f"{key}.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    def _cache_set(self, key, value):
        path = os.path.join(CACHE_DIR, f"{key}.json")
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(value, f)

    def _key_for(self, *args):
        h = hashlib.sha256("||".join(map(str, args)).encode()).hexdigest()
        return h

    def search_recent_news(self, query, days=2, use_cache=True):
        query = self._clean_query(query)
        key = self._key_for("search", query, days)
        if use_cache:
            cached = self._cache_get(key)
            if cached:
                return cached

        try:
            to_date = datetime.utcnow() - timedelta(days=2)  # FIX 2: Add -timedelta(days=2)
            from_date = to_date - timedelta(days=days)
            
            response = self.api.get_everything(
                q=query,
                language='en',
                from_param=from_date.strftime('%Y-%m-%d'),
                to=to_date.strftime('%Y-%m-%d'),
                sort_by='relevancy',
                page_size=15
            )
            
            articles = response.get('articles', [])
            out = {'found': len(articles) > 0, 'count': len(articles), 'articles': articles[:5]}
            self._cache_set(key, out)
            return out

        except Exception as e:
            print(f"❌ News API Error: {e}")
            return {'found': False, 'count': 0, 'articles': []}

    def check_trusted_sources(self, query, use_cache=True):
        query = self._clean_query(query)
        key = self._key_for("trusted", query)
        if use_cache:
            cached = self._cache_get(key)
            if cached:
                return cached

        try:
            to_date = datetime.utcnow() - timedelta(days=2)  # FIX 3: ADD these lines
            from_date = to_date - timedelta(days=2)  # FIX 3: (was missing completely!)
            
            response = self.api.get_everything(
                q=query,
                sources=','.join(self.trusted_sources[:5]),
                language='en',
                from_param=from_date.strftime('%Y-%m-%d'),  # FIX 3: ADD
                to=to_date.strftime('%Y-%m-%d'),  # FIX 3: ADD
                page_size=10
            )
            
            articles = response.get('articles', [])
            sources = list({a['source']['name'] for a in articles if a.get('source')})
            out = {'found': len(articles) > 0, 'count': len(articles), 'sources': sources}
            self._cache_set(key, out)
            return out

        except Exception as e:
            print(f"❌ Trusted source check error: {e}")
            return {'found': False, 'count': 0, 'sources': []}

    def calculate_credibility(self, query):
        recent = self.search_recent_news(query)
        trusted = self.check_trusted_sources(query)
        
        score = 0.0
        
        if trusted['found']:
            score += min(trusted['count'] * 0.15, 0.5)
        
        if recent['found']:
            score += min(recent['count'] * 0.05, 0.3)
        
        if trusted['found'] and recent['found']:
            score += 0.2
        
        return min(score, 1.0)