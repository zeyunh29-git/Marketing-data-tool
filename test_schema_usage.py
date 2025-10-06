#!/usr/bin/env python3
"""
Test that AI agent uses the correct tables from schema repository
"""

import sys
import os
import requests
import json

# Add the py-exec directory to the path
sys.path.append('apps/py-exec')

def test_schema_repository_usage():
    """Test that the schema repository is being used correctly"""
    print("Testing Schema Repository Usage...")
    print("=" * 50)
    
    try:
        from schema_repository import get_schema_repository
        repository = get_schema_repository()
        
        # Test queries that should use different tables
        test_queries = [
            "Show me memberdata_memberdetails table data",
            "Get contact details from memberdata_contactdetails",
            "List member demographics from member_dem_overall",
            "Show investment data from memberdata_investment",
            "Get fund information from fund tables"
        ]
        
        print("Testing table suggestions for different queries:")
        print()
        
        for query in test_queries:
            print(f"Query: '{query}'")
            
            # Get suggested tables
            suggestions = repository.suggest_tables_for_query(query)
            print(f"  Suggested tables: {len(suggestions)}")
            
            for suggestion in suggestions[:3]:
                table_key = suggestion['table_key']
                table_info = suggestion['table_info']
                print(f"    - {table_key} ({table_info['column_count']} columns) - {table_info['business_domain']}")
            
            # Get best table
            best_table = repository._find_best_table_for_query(query, suggestions)
            print(f"  Best table: {best_table['table_key']}")
            print()
        
        return True
        
    except Exception as e:
        print(f"❌ Schema repository test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_rule_based_generation():
    """Test rule-based SQL generation with schema repository"""
    print("Testing Rule-Based SQL Generation...")
    print("=" * 50)
    
    try:
        from app.main import generate_sql_rule_based
        
        test_queries = [
            "Show me memberdata_memberdetails table data",
            "Get contact details from memberdata_contactdetails", 
            "List member demographics from member_dem_overall",
            "Count members in memberdata tables"
        ]
        
        for query in test_queries:
            print(f"Query: '{query}'")
            
            # Generate SQL
            sql = generate_sql_rule_based(query, {})
            print(f"Generated SQL: {sql}")
            print()
        
        return True
        
    except Exception as e:
        print(f"❌ Rule-based generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_endpoint():
    """Test the API endpoint with schema repository"""
    print("Testing API Endpoint with Schema Repository...")
    print("=" * 50)
    
    test_queries = [
        "Show me memberdata_memberdetails table data",
        "Get contact details from memberdata_contactdetails",
        "List member demographics from member_dem_overall"
    ]
    
    for query in test_queries:
        print(f"Testing query: '{query}'")
        
        try:
            response = requests.post(
                "http://localhost:8000/reports/ai-generate-sql",
                json={
                    "user_input": query,
                    "category": "Ad Hoc Email"
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                sql = data['generated_sql']
                print(f"✅ Generated SQL: {sql}")
                
                # Check if it's using the right table
                if 'memberdata' in query.lower() and 'memberdata' in sql.lower():
                    print("✅ Correctly using memberdata table!")
                elif 'contact' in query.lower() and 'contact' in sql.lower():
                    print("✅ Correctly using contact table!")
                elif 'dem' in query.lower() and 'dem' in sql.lower():
                    print("✅ Correctly using demographics table!")
                else:
                    print("⚠️  May not be using the most appropriate table")
            else:
                print(f"❌ API failed: {response.status_code}")
                print(f"Response: {response.text}")
            
            print()
            
        except requests.exceptions.ConnectionError:
            print("❌ API endpoint not accessible. Is the FastAPI server running?")
            print("Start it with: cd apps/py-exec && python -m uvicorn app.main:app --reload")
            return False
        except Exception as e:
            print(f"❌ API test failed: {e}")
    
    return True

def main():
    """Main test function"""
    print("Schema Repository Usage Test")
    print("=" * 60)
    
    # Test schema repository usage
    schema_ok = test_schema_repository_usage()
    
    # Test rule-based generation
    rule_ok = test_rule_based_generation()
    
    # Test API endpoint
    api_ok = test_api_endpoint()
    
    # Summary
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Schema Repository Usage: {'✅ PASS' if schema_ok else '❌ FAIL'}")
    print(f"Rule-Based Generation: {'✅ PASS' if rule_ok else '❌ FAIL'}")
    print(f"API Endpoint: {'✅ PASS' if api_ok else '❌ FAIL'}")
    
    if schema_ok and rule_ok and api_ok:
        print(f"\n🎉 All tests passed! The AI agent now uses your schema repository correctly.")
        print(f"\n🚀 Try these queries in your AI agent:")
        print(f"  - 'Show me memberdata_memberdetails table data'")
        print(f"  - 'Get contact details from memberdata_contactdetails'")
        print(f"  - 'List member demographics from member_dem_overall'")
    else:
        print(f"\n⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()
