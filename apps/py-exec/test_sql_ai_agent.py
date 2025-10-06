#!/usr/bin/env python3
"""
Test script for SQL AI Agent v2 integration
"""

import sys
import os
import json
from pathlib import Path

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from SQL_AI_Agent_v2 import SQLAIAgent
    print("✓ Successfully imported SQL_AI_Agent_v2")
except ImportError as e:
    print(f"✗ Failed to import SQL_AI_Agent_v2: {e}")
    sys.exit(1)

def test_sql_ai_agent():
    """Test the SQL AI Agent with various queries"""
    
    # Get the path to the Excel schema file
    schema_excel_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "BISQL3 DB Object List.xlsx")
    
    if not os.path.exists(schema_excel_path):
        print(f"✗ Schema Excel file not found at: {schema_excel_path}")
        return False
    
    print(f"✓ Found schema Excel file at: {schema_excel_path}")
    
    # Initialize the SQL AI Agent
    try:
        agent = SQLAIAgent(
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
                        {"column_name": "join_date", "data_type": "date"}
                    ]
                }
            ]
        )
        print("✓ SQL AI Agent initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize SQL AI Agent: {e}")
        return False
    
    # Test queries
    test_queries = [
        "count active members (not exited, not unsubscribed) by age bands 18-34, 35-49, 49-55, 55+ in last 12 months",
        "top 100 distinct email where salutation contains 'Mr'",
        "sum balance by account_type in 2024",
        "members with age >= 55 and account_type in (Income, Pension)",
        "count all members by state",
        "show me members with balance > 100000",
        "list members by gender",
        "count members by age group",
        "show me the oldest members",
        "find members with email like '%gmail%'"
    ]
    
    print("\n" + "="*80)
    print("TESTING SQL AI AGENT V2")
    print("="*80)
    
    success_count = 0
    total_tests = len(test_queries)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nTest {i}/{total_tests}: {query}")
        print("-" * 60)
        
        try:
            sql, meta = agent.generate_sql(query)
            print(f"✓ Generated SQL:")
            print(f"  {sql}")
            print(f"✓ Metadata:")
            print(f"  {json.dumps(meta, indent=2)}")
            success_count += 1
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print("\n" + "="*80)
    print(f"TEST RESULTS: {success_count}/{total_tests} tests passed")
    print("="*80)
    
    return success_count == total_tests

def test_fastapi_integration():
    """Test the FastAPI integration"""
    print("\n" + "="*80)
    print("TESTING FASTAPI INTEGRATION")
    print("="*80)
    
    try:
        # Import the main app
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))
        from main import app, sql_ai_agent
        
        if sql_ai_agent is None:
            print("✗ SQL AI Agent not initialized in FastAPI app")
            return False
        
        print("✓ SQL AI Agent is initialized in FastAPI app")
        
        # Test the agent directly
        test_query = "count active members by state"
        sql, meta = sql_ai_agent.generate_sql(test_query)
        print(f"✓ Test query '{test_query}' generated SQL: {sql}")
        
        return True
        
    except Exception as e:
        print(f"✗ FastAPI integration test failed: {e}")
        return False

if __name__ == "__main__":
    print("SQL AI Agent v2 Integration Test")
    print("=" * 50)
    
    # Test 1: Direct SQL AI Agent functionality
    agent_test_passed = test_sql_ai_agent()
    
    # Test 2: FastAPI integration
    fastapi_test_passed = test_fastapi_integration()
    
    print("\n" + "="*80)
    print("FINAL RESULTS")
    print("="*80)
    print(f"SQL AI Agent Test: {'PASSED' if agent_test_passed else 'FAILED'}")
    print(f"FastAPI Integration Test: {'PASSED' if fastapi_test_passed else 'FAILED'}")
    
    if agent_test_passed and fastapi_test_passed:
        print("\n🎉 All tests passed! SQL AI Agent v2 is ready to use.")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        sys.exit(1)
