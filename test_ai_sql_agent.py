#!/usr/bin/env python3
"""
Test AI SQL Agent with Schema Repository
"""

import sys
import os
import requests
import json

# Add the py-exec directory to the path
sys.path.append('apps/py-exec')

def test_schema_repository():
    """Test the schema repository"""
    print("Testing Schema Repository...")
    print("=" * 40)
    
    try:
        from schema_repository import get_schema_repository
        repository = get_schema_repository()
        
        print(f"✅ Schema repository loaded successfully")
        print(f"📊 Total tables: {len(repository.repository['tables'])}")
        print(f"📊 Total columns: {repository.repository['metadata']['total_columns']}")
        
        # Test table suggestions
        suggestions = repository.suggest_tables_for_query("find members with email addresses")
        print(f"🔍 Table suggestions for 'find members with email addresses': {len(suggestions)}")
        for suggestion in suggestions[:3]:
            print(f"  - {suggestion['table_key']} ({suggestion['table_info']['business_domain']})")
        
        # Test business terminology
        terminology = repository.get_business_terminology()
        print(f"📚 Business terminology loaded:")
        print(f"  - Member terms: {len(terminology['member_terms'])}")
        print(f"  - Fund terms: {len(terminology['fund_terms'])}")
        print(f"  - System terms: {len(terminology['system_terms'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Schema repository test failed: {e}")
        return False

def test_llm_integration():
    """Test LLM integration"""
    print("\nTesting LLM Integration...")
    print("=" * 40)
    
    try:
        from llm_integration import generate_sql_with_llm
        
        # Test data
        user_input = "Show me all members with email addresses"
        schema_context = {
            "columns": [
                {"name": "member_number", "type": "varchar"},
                {"name": "first_name", "type": "varchar"},
                {"name": "last_name", "type": "varchar"},
                {"name": "email", "type": "varchar"}
            ],
            "sample_data": {
                "columns": ["member_number", "first_name", "last_name", "email"]
            }
        }
        
        print(f"🧪 Testing SQL generation for: '{user_input}'")
        
        # This will use rule-based fallback since LLM might not be configured
        sql = generate_sql_with_llm(user_input, schema_context)
        print(f"✅ Generated SQL: {sql}")
        
        return True
        
    except Exception as e:
        print(f"❌ LLM integration test failed: {e}")
        return False

def test_api_endpoint():
    """Test the API endpoint"""
    print("\nTesting API Endpoint...")
    print("=" * 40)
    
    try:
        # Test the AI generate SQL endpoint
        response = requests.post(
            "http://localhost:8000/reports/ai-generate-sql",
            json={
                "user_input": "Show me all members with email addresses",
                "category": "Ad Hoc Email"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API endpoint working")
            print(f"📝 Generated SQL: {data['generated_sql']}")
            print(f"📊 Schema context: {len(data['schema_context']['columns'])} columns")
            return True
        else:
            print(f"❌ API endpoint failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ API endpoint not accessible. Is the FastAPI server running?")
        print("Start it with: cd apps/py-exec && python -m uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"❌ API endpoint test failed: {e}")
        return False

def test_complete_workflow():
    """Test the complete workflow"""
    print("\nTesting Complete Workflow...")
    print("=" * 40)
    
    test_cases = [
        "Show me all members with email addresses",
        "Count members by age group",
        "List members from New South Wales",
        "Get members with high balance",
        "Find recent members who joined this year"
    ]
    
    print("🧪 Testing various user inputs:")
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. '{test_case}'")
        
        try:
            response = requests.post(
                "http://localhost:8000/reports/ai-generate-sql",
                json={
                    "user_input": test_case,
                    "category": "Ad Hoc Email"
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                sql = data['generated_sql']
                print(f"   ✅ Generated: {sql[:100]}{'...' if len(sql) > 100 else ''}")
            else:
                print(f"   ❌ Failed: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

def main():
    """Main test function"""
    print("AI SQL Agent Test Suite")
    print("=" * 50)
    
    # Test schema repository
    schema_ok = test_schema_repository()
    
    # Test LLM integration
    llm_ok = test_llm_integration()
    
    # Test API endpoint
    api_ok = test_api_endpoint()
    
    # Test complete workflow
    if api_ok:
        test_complete_workflow()
    
    # Summary
    print(f"\n{'='*50}")
    print("TEST SUMMARY")
    print(f"{'='*50}")
    print(f"Schema Repository: {'✅ PASS' if schema_ok else '❌ FAIL'}")
    print(f"LLM Integration: {'✅ PASS' if llm_ok else '❌ FAIL'}")
    print(f"API Endpoint: {'✅ PASS' if api_ok else '❌ FAIL'}")
    
    if schema_ok and llm_ok and api_ok:
        print(f"\n🎉 All tests passed! Your AI SQL Agent is ready to use.")
        print(f"\n🚀 Next steps:")
        print(f"  1. Start your FastAPI server: cd apps/py-exec && python -m uvicorn app.main:app --reload")
        print(f"  2. Start your React frontend: cd frontend && npm run dev")
        print(f"  3. Go to Reports → Ad Hoc Email → Click 'Use AI'")
    else:
        print(f"\n⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()
