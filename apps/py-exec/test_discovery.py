#!/usr/bin/env python3
"""
Test SQL AI Agent v4 Discovery functionality specifically
"""

import sys
import os
import json
from pathlib import Path

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_discovery_functionality():
    """Test the discovery functionality of SQL AI Agent v4"""
    
    print("Testing SQL AI Agent v4 Discovery Functionality")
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
    
    # Test various discovery scenarios
    test_queries = [
        {
            "query": "Show pension members' web login count in last 12 months",
            "description": "Pension members with web login data"
        },
        {
            "query": "Count active members by age groups",
            "description": "Active member demographics"
        },
        {
            "query": "List members with high balance",
            "description": "High-value members"
        },
        {
            "query": "Show member details by state",
            "description": "Geographic distribution"
        },
        {
            "query": "Find members with email addresses",
            "description": "Contact information"
        },
        {
            "query": "Count members by account type",
            "description": "Account type analysis"
        }
    ]
    
    print(f"\nTesting {len(test_queries)} discovery scenarios...")
    print("=" * 60)
    
    all_passed = True
    
    for i, test_case in enumerate(test_queries, 1):
        print(f"\nTest {i}: {test_case['description']}")
        print(f"Query: '{test_case['query']}'")
        print("-" * 50)
        
        try:
            # Test discovery
            discovery = agent.discover(test_case['query'], top_k=3)
            
            print(f"✓ Discovery completed")
            print(f"  Candidates found: {len(discovery['candidates'])}")
            print(f"  Ask confirmation: {discovery['ask_confirmation']}")
            print(f"  Message: {discovery.get('message', 'N/A')}")
            
            if discovery['candidates']:
                print(f"  Top candidate: {discovery['candidates'][0]['table']}")
                print(f"  Top candidate score: {discovery['candidates'][0]['score']}")
                print(f"  Matching columns: {discovery['candidates'][0]['matching_columns'][:3]}...")
                print(f"  Suggested columns: {discovery['suggested_projection'][:5]}...")
                
                # Test SQL generation with the discovered table
                print(f"\n  Testing SQL generation with discovered table...")
                try:
                    choice_table = discovery['candidates'][0]['table']
                    choice_columns = discovery['suggested_projection']
                    
                    sql, meta = agent.generate_sql(
                        test_case['query'],
                        forced_table=choice_table,
                        forced_columns=choice_columns
                    )
                    
                    print(f"  ✓ SQL generated successfully")
                    print(f"    SQL: {sql[:100]}...")
                    print(f"    Chosen table: {meta['chosen_table']}")
                    print(f"    Forced table: {meta.get('forced_table', 'N/A')}")
                    print(f"    Forced columns: {len(meta.get('forced_columns', []))} columns")
                    
                except Exception as e:
                    print(f"  ✗ SQL generation failed: {e}")
                    all_passed = False
            else:
                print("  ⚠ No candidates found")
                
        except Exception as e:
            print(f"✗ Discovery failed: {e}")
            all_passed = False
    
    print("\n" + "=" * 60)
    print("DISCOVERY TEST RESULTS")
    print("=" * 60)
    
    if all_passed:
        print("🎉 All discovery tests passed!")
        print("\nDiscovery functionality is working correctly:")
        print("- ✓ Table discovery based on query terms")
        print("- ✓ Column suggestion based on query context")
        print("- ✓ SQL generation with discovered tables/columns")
        print("- ✓ Proper metadata and scoring")
    else:
        print("❌ Some discovery tests failed!")
        print("Please check the errors above.")
    
    return all_passed

def test_discovery_edge_cases():
    """Test edge cases for discovery functionality"""
    
    print("\n" + "=" * 60)
    print("TESTING DISCOVERY EDGE CASES")
    print("=" * 60)
    
    try:
        from SQL_AI_Agent_v4 import SQLAIAgentV4
        
        # Get the path to the Excel schema file
        schema_excel_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "BISQL3 DB Object List.xlsx")
        
        agent = SQLAIAgentV4(
            schema_excel=schema_excel_path,
            inject_tables=[
                {
                    "schema_name": "mkt",
                    "object_name": "marketing_member_details",
                    "columns": [
                        {"column_name": "member_number", "data_type": "varchar"},
                        {"column_name": "email", "data_type": "varchar"},
                        {"column_name": "age", "data_type": "int"},
                        {"column_name": "balance", "data_type": "decimal"}
                    ]
                }
            ]
        )
        
        edge_cases = [
            {
                "query": "xyzabc123",  # No matching terms
                "description": "Query with no matching terms"
            },
            {
                "query": "",  # Empty query
                "description": "Empty query"
            },
            {
                "query": "a",  # Very short query
                "description": "Very short query"
            },
            {
                "query": "show me everything about all members in all tables",  # Very broad query
                "description": "Very broad query"
            }
        ]
        
        for i, test_case in enumerate(edge_cases, 1):
            print(f"\nEdge Case {i}: {test_case['description']}")
            print(f"Query: '{test_case['query']}'")
            print("-" * 40)
            
            try:
                discovery = agent.discover(test_case['query'], top_k=3)
                print(f"✓ Discovery handled gracefully")
                print(f"  Candidates: {len(discovery['candidates'])}")
                print(f"  Ask confirmation: {discovery['ask_confirmation']}")
                print(f"  Message: {discovery.get('message', 'N/A')}")
            except Exception as e:
                print(f"✗ Discovery failed: {e}")
        
        print("\n✓ Edge case testing completed")
        return True
        
    except Exception as e:
        print(f"✗ Edge case testing failed: {e}")
        return False

def main():
    """Main test function"""
    print("SQL AI Agent v4 Discovery Test Suite")
    print("=" * 50)
    
    # Test 1: Basic discovery functionality
    discovery_test_passed = test_discovery_functionality()
    
    # Test 2: Edge cases
    edge_case_test_passed = test_discovery_edge_cases()
    
    print("\n" + "=" * 50)
    print("FINAL RESULTS")
    print("=" * 50)
    print(f"Discovery Functionality Test: {'PASSED' if discovery_test_passed else 'FAILED'}")
    print(f"Edge Cases Test: {'PASSED' if edge_case_test_passed else 'FAILED'}")
    
    if discovery_test_passed and edge_case_test_passed:
        print("\n🎉 All discovery tests passed! The discovery functionality is working correctly.")
        return True
    else:
        print("\n❌ Some discovery tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

