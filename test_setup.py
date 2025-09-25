#!/usr/bin/env python3
"""
Simple test script to verify the application setup
"""

import requests
import time
import sys

def test_weaviate():
    """Test Weaviate connection"""
    try:
        response = requests.get("http://localhost:8080/v1/.well-known/ready", timeout=5)
        if response.status_code == 200:
            print("✅ Weaviate is running and ready")
            return True
        else:
            print(f"❌ Weaviate returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Weaviate connection failed: {e}")
        return False

def test_backend():
    """Test backend API"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend API is running: {data}")
            return True
        else:
            print(f"❌ Backend API returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend API connection failed: {e}")
        return False

def test_frontend():
    """Test frontend"""
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend is running")
            return True
        else:
            print(f"❌ Frontend returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Frontend connection failed: {e}")
        return False

def main():
    print("🧪 Testing HTML Content Search Application Setup")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Test each component
    tests = [
        ("Weaviate Vector Database", test_weaviate),
        ("Backend API", test_backend),
        ("Frontend", test_frontend)
    ]
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if not test_func():
            all_tests_passed = False
    
    print("\n" + "=" * 50)
    if all_tests_passed:
        print("🎉 All tests passed! The application is ready to use.")
        print("\n📍 Access the application at: http://localhost:3000")
    else:
        print("❌ Some tests failed. Please check the setup and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()