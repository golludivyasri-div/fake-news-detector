import requests
import json
from datetime import datetime, timedelta

def check_api_status(api_key):
    """Check if API is working and what the response looks like"""
    
    # Use a very simple query that should always return results
    # Search for "technology" from 2 days ago
    from_date = (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')
    
    url = f"https://newsapi.org/v2/everything?q=technology&from={from_date}&language=en&sortBy=publishedAt&pageSize=5&apiKey={api_key}"
    
    response = requests.get(url)
    data = response.json()
    
    print(f"Status Code: {response.status_code}")
    print(f"API Status: {data.get('status')}")
    print(f"Total Results: {data.get('totalResults', 0)}")
    
    if data.get('status') == 'error':
        print(f"Error Code: {data.get('code')}")
        print(f"Error Message: {data.get('message')}")
    
    if data.get('totalResults', 0) > 0:
        print(f"✓ API is working! Found {data['totalResults']} articles")
    else:
        print("✗ No articles found")
    
    return data

# Test it
api_key = "f52083024a3a4ff1acde32c27a03ba3a"
check_api_status(api_key)
