#!/usr/bin/env python3
"""
Test script to verify improved HTML context extraction is working properly
"""

import requests
import json
from bs4 import BeautifulSoup

def test_search_with_html_context():
    """Test the search endpoint to see if refined HTML context is being returned"""
    
    # Test URL and query
    test_url = "https://smarter.codes"
    test_query = "AI"
    
    # API endpoint
    api_url = "http://localhost:8000/search"
    
    try:
        print(f"🔍 Searching for '{test_query}' on {test_url}")
        
        # Make search request
        response = requests.post(api_url, json={
            "url": test_url,
            "query": test_query
        })
        
        if response.status_code == 200:
            results = response.json()
            print(f"✅ Search successful! Found {len(results)} results")
            
            # Analyze each result
            for i, result in enumerate(results[:3]):  # Check first 3 results
                print(f"\n📄 Result {i+1}:")
                print(f"Content: {result['content'][:150]}...")
                print(f"Score: {result['score']:.3f} ({result['score']*100:.1f}%)")
                print(f"Token count: {result['token_count']}")
                
                if 'html_context' in result and result['html_context']:
                    html_context = result['html_context']
                    print(f"🔍 HTML Context ({len(html_context)} chars):")
                    
                    # Parse and analyze the HTML
                    try:
                        soup = BeautifulSoup(html_context, 'html.parser')
                        root_tag = soup.find()
                        if root_tag:
                            print(f"   Root element: <{root_tag.name}>")
                            if root_tag.get('class'):
                                print(f"   Classes: {', '.join(root_tag.get('class'))}")
                        
                        # Show first few lines of HTML
                        html_lines = html_context.split('\n')[:4]
                        for line in html_lines:
                            if line.strip():
                                print(f"   {line.strip()[:80]}...")
                                
                    except Exception as e:
                        print(f"   Raw HTML: {html_context[:100]}...")
                        
                else:
                    print("❌ No HTML context found in result")
                    
        else:
            print(f"❌ Search failed with status {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the backend is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_content_extraction():
    """Test the content extraction directly"""
    print("\n🧪 Testing content extraction...")
    
    try:
        # Test the health endpoint first
        health_response = requests.get("http://localhost:8000/health")
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"✅ Backend health: {health_data['status']}")
            print(f"✅ Weaviate: {health_data.get('weaviate', 'unknown')}")
        else:
            print("⚠️ Backend health check failed")
            
    except Exception as e:
        print(f"❌ Health check error: {e}")

if __name__ == "__main__":
    print("🧪 Testing Improved HTML Context Extraction...")
    test_content_extraction()
    test_search_with_html_context()