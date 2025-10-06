#!/usr/bin/env python3
"""
Simple script to test if the FastAPI backend is running
"""

import requests
import sys

def test_backend():
    """Test if the backend is running and accessible"""
    base_url = "http://localhost:8000"
    
    print("🔍 Testing FastAPI Backend Connection")
    print("=" * 40)
    
    # Test 1: Basic health check
    try:
        response = requests.get(f"{base_url}/docs")
        if response.status_code == 200:
            print("✅ FastAPI server is running (docs accessible)")
        else:
            print(f"⚠️  FastAPI server responded with status {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to FastAPI server at http://localhost:8000")
        print("   Make sure the server is running with: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        return False
    except Exception as e:
        print(f"❌ Error connecting to server: {e}")
        return False
    
    # Test 2: Test the categories endpoint
    try:
        response = requests.get(f"{base_url}/data-execution/categories")
        if response.status_code == 200:
            categories = response.json()
            print(f"✅ Categories endpoint working - found {len(categories)} categories")
            for cat in categories:
                print(f"   - {cat['event_category']}")
        else:
            print(f"❌ Categories endpoint failed with status {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error testing categories endpoint: {e}")
    
    # Test 3: Test events endpoint (if categories exist)
    try:
        response = requests.get(f"{base_url}/data-execution/categories")
        if response.status_code == 200:
            categories = response.json()
            if categories:
                first_category = categories[0]['event_category']
                response = requests.get(f"{base_url}/data-execution/events/{first_category}")
                if response.status_code == 200:
                    events = response.json()
                    print(f"✅ Events endpoint working - found {len(events)} events for category '{first_category}'")
                else:
                    print(f"❌ Events endpoint failed with status {response.status_code}")
                    print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error testing events endpoint: {e}")
    
    print("\n" + "=" * 40)
    print("🏁 Backend connection test completed!")
    return True

if __name__ == "__main__":
    test_backend()
