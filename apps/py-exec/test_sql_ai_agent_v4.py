#!/usr/bin/env python3
"""
Test script for SQL AI Agent v4 with discovery pattern
"""

import sys
import os
import json
from pathlib import Path

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_sql_ai_agent_v4():
    """Test the SQL AI Agent v4 with discovery pattern"""
    
    print("Testing SQL AI Agent v4 with Discovery Pattern")
    print("=" * 60)
    
    try:
        from SQL_AI_Agent_v4 import SQLAIAgentV4
        print("✓ Successfully imported SQL_AI_Agent_v4")
    except ImportError as e:
        print(f"✗ Failed to import SQL_AI_Agent_v4: {e}")
        return False
    
    # Get the path to the Excel schema file
    schema_excel_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "BISQL3 DB Object List.xlsx")
    
    if not os.path.exists(schema_excel_path):
        print(f"✗ Schema Excel file not found at: {schema_excel_path}")
        return False
    
    print(f"✓ Found schema Excel file at: {schema_excel_path}")
    
    # Initialize the SQL AI Agent v4
    try:
        agent = SQLAIAgentV4(
            schema_excel=schema_excel_path,
            inject_tables=[
                {
                    "schema_name": "mkt",
                    "object_name": "marketing_member_details",
                    "columns": [
                        {"column_name": "member_number", "data_type": "varchar"},
                        {"column_name": "personid", "data_type": "int"},
                        {"column_name": "email", "data_type": "varchar"},
                        {"column_name": "salutation", "data_type": "varchar"},
                        {"column_name": "exited", "data_type": "char"},
                        {"column_name": "unsub", "data_type": "char"},
                        {"column_name": "date_joined_fund", "data_type": "date"},
                        {"column_name": "exit_date", "data_type": "date"},
                        {"column_name": "age", "data_type": "int"},
                        {"column_name": "account_type", "data_type": "varchar"},
                        {"column_name": "first_name", "data_type": "varchar"},
                        {"column_name": "last_name", "data_type": "varchar"},
                        {"column_name": "gender", "data_type": "varchar"},
                        {"column_name": "state", "data_type": "varchar"},
                        {"column_name": "balance", "data_type": "decimal"},
                        {"column_name": "deceased", "data_type": "char"},
                        {"column_name": "sub_fund", "data_type": "varchar"},
                        {"column_name": "employer", "data_type": "varchar"},
                        {"column_name": "tenure_years", "data_type": "decimal"},
                        {"column_name": "join_date", "data_type": "date"},
                        {"column_name": "web_login_count", "data_type": "int"},
                        {"column_name": "last_web_login", "data_type": "datetime"}
                    ]
                }
            ]
        )
        print("✓ SQL AI Agent v4 initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize SQL AI Agent v4: {e}")
        return False
    
    # Test discovery pattern
    test_queries = [
        "Show pension members' web login count in last 12 months",
        "Count active members by age groups",
        "List members with high balance",
        "Show member details by state"
    ]
    
    print("\n" + "=" * 60)
    print("TESTING DISCOVERY PATTERN")
    print("=" * 60)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nTest {i}: {query}")
        print("-" * 40)
        
        try:
            # Step 1: Discovery
            discovery = agent.discover(query, top_k=3)
            print(f"✓ Discovery completed")
            print(f"  Candidates: {len(discovery['candidates'])}")
            print(f"  Ask confirmation: {discovery['ask_confirmation']}")
            print(f"  Suggested columns: {discovery['suggested_projection'][:5]}...")
            
            if discovery['candidates']:
                # Step 2: Generate SQL with first candidate
                choice_table = discovery['candidates'][0]['table']
                choice_columns = discovery['suggested_projection']
                
                sql, meta = agent.generate_sql(
                    query,
                    forced_table=choice_table,
                    forced_columns=choice_columns
                )
                
                print(f"✓ SQL generated with table: {choice_table}")
                print(f"  SQL: {sql[:100]}...")
                print(f"  Metadata: {json.dumps(meta, indent=2)[:200]}...")
            else:
                print("  No candidates found")
                
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    print("\n" + "=" * 60)
    print("✓ All discovery pattern tests passed!")
    return True

def test_fastapi_integration():
    """Test the FastAPI integration with v4"""
    print("\n" + "=" * 60)
    print("TESTING FASTAPI INTEGRATION")
    print("=" * 60)
    
    try:
        # Import the main app
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))
        from main import app, sql_ai_agent_v4
        
        if sql_ai_agent_v4 is None:
            print("✗ SQL AI Agent v4 not initialized in FastAPI app")
            return False
        
        print("✓ SQL AI Agent v4 is initialized in FastAPI app")
        
        # Test discovery endpoint
        from fastapi.testclient import TestClient
        client = TestClient(app)
        
        # Test discovery
        discovery_request = {
            "user_input": "Show pension members' web login count",
            "top_k": 3
        }
        
        response = client.post("/reports/sql-ai-agent/discover", json=discovery_request)
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Discovery endpoint working")
            print(f"  Found {len(data['candidates'])} candidates")
            print(f"  Suggested columns: {data['suggested_projection'][:3]}...")
            
            # Test generation if we have candidates
            if data['candidates']:
                generate_request = {
                    "user_input": "Show pension members' web login count",
                    "table": data['candidates'][0]['table'],
                    "columns": data['suggested_projection'],
                    "execute_query": False
                }
                
                response = client.post("/reports/sql-ai-agent/generate", json=generate_request)
                
                if response.status_code == 200:
                    result = response.json()
                    print("✓ Generation endpoint working")
                    print(f"  Generated SQL: {result['generated_sql'][:100]}...")
                    return True
                else:
                    print(f"✗ Generation endpoint failed: {response.status_code}")
                    return False
            else:
                print("  No candidates to test generation")
                return True
        else:
            print(f"✗ Discovery endpoint failed: {response.status_code}")
            return False
        
    except Exception as e:
        print(f"✗ FastAPI integration test failed: {e}")
        return False

def main():
    """Main test function"""
    print("SQL AI Agent v4 Discovery Pattern Test")
    print("=" * 50)
    
    # Test 1: Direct SQL AI Agent v4 functionality
    agent_test_passed = test_sql_ai_agent_v4()
    
    # Test 2: FastAPI integration
    fastapi_test_passed = test_fastapi_integration()
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    print(f"SQL AI Agent v4 Test: {'PASSED' if agent_test_passed else 'FAILED'}")
    print(f"FastAPI Integration Test: {'PASSED' if fastapi_test_passed else 'FAILED'}")
    
    if agent_test_passed and fastapi_test_passed:
        print("\n🎉 All tests passed! SQL AI Agent v4 with discovery pattern is ready to use.")
        print("\nNew endpoints available:")
        print("- POST /reports/sql-ai-agent/discover - Discover tables and suggest columns")
        print("- POST /reports/sql-ai-agent/generate - Generate SQL with confirmed table/columns")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

