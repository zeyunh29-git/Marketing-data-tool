#!/usr/bin/env python3
import requests
import json
import sys

def test_discovery():
    """Test the discovery endpoint"""
    url = "http://localhost:8000/reports/sql-ai-agent/discover"
    payload = {
        "user_input": "Show pension members' web login count in last 12 month and when is the latest web login time with general user details like sub fund, member number, first name, last name and age",
        "top_k": 3
    }
    
    try:
        print("Testing discovery endpoint...")
        print(f"URL: {url}")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(url, json=payload, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS - Discovery Response:")
            print(json.dumps(result, indent=2))
            return result
        else:
            print(f"ERROR - Status: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("ERROR - Cannot connect to server. Is the backend running on port 8000?")
        return None
    except Exception as e:
        print(f"ERROR - {str(e)}")
        return None

def test_health():
    """Test if the server is running"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        print(f"Health check - Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ Backend server is running")
            return True
        else:
            print("✗ Backend server returned error")
            return False
    except Exception as e:
        print(f"✗ Backend server not accessible: {str(e)}")
        return False

if __name__ == "__main__":
    print("=== SQL AI Agent Discovery Test ===")
    
    # First check if server is running
    if not test_health():
        print("\nPlease start the backend server first using:")
        print("cd apps\\py-exec\\app")
        print("python -m uvicorn main:app --host 0.0.0.0 --port 8000")
        sys.exit(1)
    
    print("\n" + "="*50)
    
    # Test discovery
    result = test_discovery()
    
    if result and result.get("ask_confirmation"):
        print("\n✓ Discovery phase working correctly!")
        print("The system should now ask for user confirmation before generating SQL.")
    elif result:
        print("\n⚠ Discovery returned results but ask_confirmation is False")
    else:
        print("\n✗ Discovery phase failed")
