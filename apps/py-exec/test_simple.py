#!/usr/bin/env python3
"""
Simple test script to check SQL AI Agent v4 functionality
"""

import sys
import os
import json
from pathlib import Path

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_functionality():
    """Test basic SQL AI Agent v4 functionality"""
    
    print("Testing SQL AI Agent v4 Basic Functionality")
    print("=" * 50)
    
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
    
    # Test discovery
    print("\nTesting Discovery...")
    try:
        discovery = agent.discover("Show pension members' web login count", top_k=3)
        print(f"✓ Discovery completed: {len(discovery['candidates'])} candidates found")
        print(f"  Ask confirmation: {discovery['ask_confirmation']}")
        print(f"  Suggested columns: {discovery['suggested_projection'][:3]}...")
    except Exception as e:
        print(f"✗ Discovery failed: {e}")
        return False
    
    # Test SQL generation
    print("\nTesting SQL Generation...")
    try:
        if discovery['candidates']:
            choice_table = discovery['candidates'][0]['table']
            choice_columns = discovery['suggested_projection']
            
            sql, meta = agent.generate_sql(
                "Show pension members' web login count",
                forced_table=choice_table,
                forced_columns=choice_columns
            )
            
            print(f"✓ SQL generated successfully")
            print(f"  Table: {choice_table}")
            print(f"  SQL: {sql[:100]}...")
            print(f"  Metadata keys: {list(meta.keys())}")
        else:
            print("  No candidates to test generation")
    except Exception as e:
        print(f"✗ SQL generation failed: {e}")
        return False
    
    print("\n✓ All basic functionality tests passed!")
    return True

def test_fastapi_import():
    """Test if FastAPI can be imported and basic app creation"""
    
    print("\nTesting FastAPI Import...")
    print("=" * 30)
    
    try:
        import fastapi
        print(f"✓ FastAPI version: {fastapi.__version__}")
    except ImportError as e:
        print(f"✗ FastAPI import failed: {e}")
        return False
    
    try:
        import uvicorn
        print(f"✓ Uvicorn version: {uvicorn.__version__}")
    except ImportError as e:
        print(f"✗ Uvicorn import failed: {e}")
        return False
    
    try:
        from app.main import app
        print("✓ FastAPI app imported successfully")
        print(f"  App title: {app.title}")
        print(f"  App version: {app.version}")
    except ImportError as e:
        print(f"✗ FastAPI app import failed: {e}")
        return False
    except Exception as e:
        print(f"✗ FastAPI app creation failed: {e}")
        return False
    
    print("✓ FastAPI tests passed!")
    return True

def main():
    """Main test function"""
    print("SQL AI Agent v4 Simple Test")
    print("=" * 40)
    
    # Test 1: Basic functionality
    basic_test_passed = test_basic_functionality()
    
    # Test 2: FastAPI import
    fastapi_test_passed = test_fastapi_import()
    
    print("\n" + "=" * 40)
    print("FINAL RESULTS")
    print("=" * 40)
    print(f"Basic Functionality Test: {'PASSED' if basic_test_passed else 'FAILED'}")
    print(f"FastAPI Import Test: {'PASSED' if fastapi_test_passed else 'FAILED'}")
    
    if basic_test_passed and fastapi_test_passed:
        print("\n🎉 All tests passed! The system is ready to use.")
        return True
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
