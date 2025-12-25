# api/factcheck_api.py
import requests
from config import GOOGLE_FC_API_KEY, GOOGLE_FC_API_URL, CACHE_DIR
import os, json, hashlib

class FactCheckAPI:
    def __init__(self):
        if not GOOGLE_FC_API_KEY:
            raise ValueError("GOOGLE_FC_API_KEY not set in environment/.env")
        self.api_key =GOOGLE_FC_API_KEY
        self.api_url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
        os.makedirs(CACHE_DIR, exist_ok=True)

    def _key_for(self, *args):
        return hashlib.sha256("||".join(map(str,args)).encode()).hexdigest()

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

    def search_claim(self, claim, use_cache=True):
        key = self._key_for("fact", claim)
        if use_cache:
            cached = self._cache_get(key)
            if cached:
                return cached
        try:
            params = {'query': claim, 'key': self.api_key, 'languageCode': 'en', 'pageSize': 5}
            resp = requests.get(self.api_url, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                claims = data.get('claims', [])
                results = self._parse_results(claims)
                out = {'found': len(claims) > 0, 'count': len(claims), 'results': results}
                self._cache_set(key, out)
                return out
            else:
                return {'found': False, 'count': 0, 'results': []}
        except Exception as e:
            print(f"❌ Fact Check API Error: {e}")
            return {'found': False, 'count': 0, 'results': []}

    def _parse_results(self, claims):
        results = []
        for claim_data in claims:
            claim_text = claim_data.get('text', '')
            reviews = claim_data.get('claimReview', [])
            for review in reviews:
                results.append({
                    'claim': claim_text,
                    'rating': review.get('textualRating', 'Unknown'),
                    'source': review.get('publisher', {}).get('name', 'Unknown')
                })
        return results

    def calculate_score(self, claim):
        result = self.search_claim(claim)
        if not result['found']:
            return 0.0
        ratings = [r['rating'].lower() for r in result['results']]
        false_keywords = ['false', 'fake', 'misleading', 'incorrect']
        true_keywords = ['true', 'correct', 'verified', 'accurate']
        false_count = sum(1 for r in ratings if any(k in r for k in false_keywords))
        true_count = sum(1 for r in ratings if any(k in r for k in true_keywords))
        if false_count > true_count:
            return -0.3
        elif true_count > false_count:
            return 0.2
        return 0.0