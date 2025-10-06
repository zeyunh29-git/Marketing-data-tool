#!/usr/bin/env python3
"""
Test script to verify SQL AI Agent v2 integration with FastAPI
"""

import sys
import os
import json
from pathlib import Path

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_sql_ai_agent_integration():
    """Test the SQL AI Agent integration with FastAPI main.py"""
    
    print("Testing SQL AI Agent v2 Integration with FastAPI")
    print("=" * 60)
    
    try:
        # Import the main app
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))
        from main import app, sql_ai_agent
        
        if sql_ai_agent is None:
            print("✗ SQL AI Agent not initialized in FastAPI app")
            return False
        
        print("✓ SQL AI Agent is initialized in FastAPI app")
        
        # Test the agent directly with various queries
        test_queries = [
            "count active members by state",
            "show me members with age > 50",
            "list members by gender",
            "count members with balance > 100000"
        ]
        
        print("\nTesting SQL generation:")
        print("-" * 40)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\nTest {i}: {query}")
            try:
                sql, meta = sql_ai_agent.generate_sql(query)
                print(f"✓ Generated SQL: {sql}")
                print(f"✓ Metadata: {json.dumps(meta, indent=2)}")
            except Exception as e:
                print(f"✗ Error: {e}")
                return False
        
        print("\n" + "=" * 60)
        print("✓ All integration tests passed!")
        print("✓ SQL AI Agent v2 is successfully integrated with FastAPI")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"✗ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fastapi_endpoints():
    """Test the FastAPI endpoints for SQL AI Agent"""
    
    print("\nTesting FastAPI Endpoints")
    print("=" * 60)
    
    try:
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))
        from main import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        
        # Test the test endpoint
        print("Testing /reports/sql-ai-agent/test endpoint...")
        response = client.get("/reports/sql-ai-agent/test")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Test endpoint returned: {data['status']}")
            print(f"✓ Agent available: {data['agent_available']}")
            print(f"✓ Successful tests: {data['successful_tests']}/{data['total_tests']}")
        else:
            print(f"✗ Test endpoint failed with status: {response.status_code}")
            return False
        
        # Test the main SQL AI Agent endpoint
        print("\nTesting /reports/sql-ai-agent endpoint...")
        test_request = {
            "user_input": "count active members by state",
            "execute_query": False
        }
        
        response = client.post("/reports/sql-ai-agent", json=test_request)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ SQL AI Agent endpoint returned SQL: {data['generated_sql']}")
            print(f"✓ Metadata: {json.dumps(data['metadata'], indent=2)}")
        else:
            print(f"✗ SQL AI Agent endpoint failed with status: {response.status_code}")
            print(f"Error: {response.text}")
            return False
        
        print("\n✓ All FastAPI endpoint tests passed!")
        return True
        
    except Exception as e:
        print(f"✗ FastAPI endpoint test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("SQL AI Agent v2 FastAPI Integration Test")
    print("=" * 50)
    
    # Test 1: Basic integration
    integration_test_passed = test_sql_ai_agent_integration()
    
    # Test 2: FastAPI endpoints
    endpoint_test_passed = test_fastapi_endpoints()
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    print(f"Integration Test: {'PASSED' if integration_test_passed else 'FAILED'}")
    print(f"FastAPI Endpoints Test: {'PASSED' if endpoint_test_passed else 'FAILED'}")
    
    if integration_test_passed and endpoint_test_passed:
        print("\n🎉 All tests passed! SQL AI Agent v2 is fully integrated and ready to use.")
        print("\nAvailable endpoints:")
        print("- GET /reports/sql-ai-agent/test - Test the SQL AI Agent")
        print("- POST /reports/sql-ai-agent - Generate SQL with optional execution")
        print("\nExample usage:")
        print('curl -X POST "http://localhost:8000/reports/sql-ai-agent" \\')
        print('  -H "Content-Type: application/json" \\')
        print('  -d \'{"user_input": "count active members by state", "execute_query": false}\'')
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        sys.exit(1)
