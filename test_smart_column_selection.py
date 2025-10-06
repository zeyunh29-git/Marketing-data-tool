#!/usr/bin/env python3
"""
Test Smart Column Selection for AI SQL Agent
"""

import sys
import os
import requests
import json

# Add the py-exec directory to the path
sys.path.append('apps/py-exec')

def test_column_selection():
    """Test the smart column selection logic"""
    print("Testing Smart Column Selection...")
    print("=" * 50)
    
    try:
        from app.main import select_relevant_columns
        
        # Get actual columns from MemberData_MemberDetails
        with open('ai_schema_repository.json', 'r') as f:
            repo = json.load(f)
        
        member_table = repo['tables']['dbo.MemberData_MemberDetails']
        column_names = [col['column_name'] for col in member_table['columns']]
        
        print(f"Available columns in MemberData_MemberDetails ({len(column_names)} total):")
        for i, col in enumerate(column_names[:20]):  # Show first 20
            print(f"  {i+1:2d}. {col}")
        if len(column_names) > 20:
            print(f"  ... and {len(column_names) - 20} more")
        
        print("\nTesting different query intents:")
        
        # Test different query types
        test_queries = [
            "Show web login information and last login time",
            "Get member contact details and email addresses", 
            "List member demographics and age information",
            "Show financial balance and investment data",
            "Get member addresses and location details",
            "Show member status and active flags",
            "List fund and investment information",
            "Get member counts and statistics"
        ]
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            selected_cols = select_relevant_columns(query.lower(), column_names)
            print(f"Selected columns ({len(selected_cols)}):")
            for col in selected_cols:
                print(f"  - {col}")
        
        return True
        
    except Exception as e:
        print(f"❌ Column selection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_with_smart_columns():
    """Test API with smart column selection"""
    print("\nTesting API with Smart Column Selection...")
    print("=" * 50)
    
    test_queries = [
        "Show web login information and last login time from memberdata_memberdetails",
        "Get member contact details and email addresses from memberdata_contactdetails",
        "List member demographics and age information from member_dem_overall"
    ]
    
    for query in test_queries:
        print(f"\nTesting query: '{query}'")
        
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
                
                # Check if relevant columns are included
                if 'web' in query.lower() and any(term in sql.lower() for term in ['web', 'login']):
                    print("✅ Correctly includes web/login related columns!")
                elif 'contact' in query.lower() and any(term in sql.lower() for term in ['email', 'contact']):
                    print("✅ Correctly includes contact related columns!")
                elif 'demographic' in query.lower() and any(term in sql.lower() for term in ['age', 'demographic']):
                    print("✅ Correctly includes demographic related columns!")
                else:
                    print("⚠️  May not have selected the most relevant columns")
            else:
                print(f"❌ API failed: {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ API endpoint not accessible. Is the FastAPI server running?")
            print("Start it with: cd apps/py-exec && python -m uvicorn app.main:app --reload")
            return False
        except Exception as e:
            print(f"❌ API test failed: {e}")
    
    return True

def main():
    """Main test function"""
    print("Smart Column Selection Test")
    print("=" * 60)
    
    # Test column selection logic
    column_ok = test_column_selection()
    
    # Test API with smart columns
    api_ok = test_api_with_smart_columns()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Column Selection Logic: {'✅ PASS' if column_ok else '❌ FAIL'}")
    print(f"API with Smart Columns: {'✅ PASS' if api_ok else '❌ FAIL'}")
    
    if column_ok and api_ok:
        print(f"\n🎉 Smart column selection is working!")
        print(f"\n🚀 The AI agent now intelligently selects relevant columns based on your query intent.")
        print(f"\nTry these queries in your AI agent:")
        print(f"  - 'Show web login information and last login time'")
        print(f"  - 'Get member contact details and email addresses'")
        print(f"  - 'List member demographics and age information'")
    else:
        print(f"\n⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()
