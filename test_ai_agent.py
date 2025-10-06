#!/usr/bin/env python3
"""
Test script for AI Agent SQL generation functionality
"""

import requests
import json

def test_ai_agent():
    """Test the AI agent endpoint"""
    base_url = "http://localhost:8000"
    
    # Test cases
    test_cases = [
        {
            "user_input": "Show me all members with email addresses",
            "category": "Ad Hoc Email"
        },
        {
            "user_input": "Count members by age group",
            "category": "Ad Hoc Email"
        },
        {
            "user_input": "List members from New South Wales",
            "category": "Ad Hoc Post"
        },
        {
            "user_input": "Get members with high balance",
            "category": "Ad Hoc Email"
        }
    ]
    
    print("Testing AI Agent SQL Generation...")
    print("=" * 50)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest Case {i}: {test_case['user_input']}")
        print("-" * 30)
        
        try:
            response = requests.post(
                f"{base_url}/reports/ai-generate-sql",
                json=test_case,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success!")
                print(f"Generated SQL: {data['generated_sql']}")
                print(f"Schema Context: {len(data['schema_context']['columns'])} columns available")
            else:
                print(f"❌ Failed with status {response.status_code}")
                print(f"Error: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection failed - Make sure the backend server is running on port 8000")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("AI Agent testing completed!")

if __name__ == "__main__":
    test_ai_agent()
