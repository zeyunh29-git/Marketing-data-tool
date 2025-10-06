#!/usr/bin/env python3
"""
Test script for SQL AI Agent v4 discovery endpoints
"""

import sys
import os
import json
import requests
from pathlib import Path

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_discovery_endpoints():
    """Test the discovery endpoints"""
    
    print("Testing SQL AI Agent v4 Discovery Endpoints")
    print("=" * 60)
    
    # Test discovery endpoint
    discovery_url = "http://localhost:8000/reports/sql-ai-agent/discover"
    generate_url = "http://localhost:8000/reports/sql-ai-agent/generate"
    
    test_queries = [
        "Show pension members' web login count in last 12 months",
        "Count active members by age groups",
        "List members with high balance",
        "Show member details by state"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nTest {i}: {query}")
        print("-" * 40)
        
        try:
            # Step 1: Discovery
            discovery_request = {
                "user_input": query,
                "top_k": 3
            }
            
            response = requests.post(discovery_url, json=discovery_request, timeout=30)
            
            if response.status_code == 200:
                discovery = response.json()
                print(f"✓ Discovery successful")
                print(f"  Candidates: {len(discovery['candidates'])}")
                print(f"  Ask confirmation: {discovery['ask_confirmation']}")
                print(f"  Suggested columns: {discovery['suggested_projection'][:3]}...")
                
                if discovery['candidates']:
                    # Step 2: Generate SQL
                    generate_request = {
                        "user_input": query,
                        "table": discovery['candidates'][0]['table'],
                        "columns": discovery['suggested_projection'],
                        "execute_query": False
                    }
                    
                    response = requests.post(generate_url, json=generate_request, timeout=30)
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✓ SQL generation successful")
                        print(f"  Table: {result['confirmed_table']}")
                        print(f"  SQL: {result['generated_sql'][:100]}...")
                        print(f"  Columns: {len(result['confirmed_columns'])}")
                    else:
                        print(f"✗ SQL generation failed: {response.status_code}")
                        print(f"  Error: {response.text}")
                else:
                    print("  No candidates found for generation")
            else:
                print(f"✗ Discovery failed: {response.status_code}")
                print(f"  Error: {response.text}")
                
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print("\n" + "=" * 60)
    print("Discovery endpoint tests completed!")

def test_server_health():
    """Test if the server is running"""
    print("Testing server health...")
    
    try:
        response = requests.get("http://localhost:8000/health", timeout=10)
        if response.status_code == 200:
            print("✓ Server is running")
            return True
        else:
            print(f"✗ Server health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Server not accessible: {e}")
        return False

def main():
    """Main test function"""
    print("SQL AI Agent v4 Discovery Endpoints Test")
    print("=" * 50)
    
    # Test server health
    if not test_server_health():
        print("\n❌ Server is not running. Please start the server first:")
        print("  cd apps/py-exec/app")
        print("  python -m uvicorn main:app --host 0.0.0.0 --port 8000")
        return False
    
    # Test discovery endpoints
    test_discovery_endpoints()
    
    print("\n🎉 Discovery endpoint tests completed!")
    print("\nAvailable endpoints:")
    print("- POST /reports/sql-ai-agent/discover - Discover tables and suggest columns")
    print("- POST /reports/sql-ai-agent/generate - Generate SQL with confirmed table/columns")
    print("- POST /reports/sql-ai-agent - Original v2 endpoint")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

