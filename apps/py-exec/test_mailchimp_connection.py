"""
Comprehensive test script for Mailchimp service connection
Tests both with and without database connection
"""

import sys
import os
import requests
import json

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mailchimp_service import MailchimpService

def test_mailchimp_without_db():
    """Test Mailchimp service without database connection (mock mode)"""
    print("=" * 60)
    print("TESTING MAILCHIMP SERVICE WITHOUT DATABASE CONNECTION")
    print("=" * 60)
    
    try:
        # Initialize service without database connection
        service = MailchimpService()
        print("✅ MailchimpService initialized successfully (mock mode)")
        
        # Test connection
        print("\n🔍 Testing connection...")
        result = service.test_connection()
        print(f"Connection result: {json.dumps(result, indent=2)}")
        
        # Test getting audiences
        print("\n📋 Testing get_audiences...")
        audiences = service.get_audiences()
        print(f"Found {len(audiences)} audiences:")
        for audience in audiences:
            print(f"  - {audience['name']} (ID: {audience['id']}, Members: {audience['member_count']})")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing without database: {e}")
        return False

def test_mailchimp_with_db():
    """Test Mailchimp service with database connection"""
    print("\n" + "=" * 60)
    print("TESTING MAILCHIMP SERVICE WITH DATABASE CONNECTION")
    print("=" * 60)
    
    try:
        # Import database connection function
        from app.main import cn
        
        # Initialize service with database connection
        service = MailchimpService(db_connection_func=cn)
        print("✅ MailchimpService initialized with database connection")
        
        # Test connection
        print("\n🔍 Testing connection...")
        result = service.test_connection()
        print(f"Connection result: {json.dumps(result, indent=2)}")
        
        # Test getting audiences
        print("\n📋 Testing get_audiences...")
        audiences = service.get_audiences()
        print(f"Found {len(audiences)} audiences:")
        for audience in audiences:
            print(f"  - {audience['name']} (ID: {audience['id']}, Members: {audience['member_count']})")
        
        # Test getting sync runs
        print("\n📊 Testing get_sync_runs...")
        runs = service.get_sync_runs(5)
        print(f"Found {len(runs)} sync runs")
        for run in runs:
            print(f"  - Run {run.get('run_id', 'N/A')[:8]}... - {run.get('status', 'N/A')} - {run.get('audience_name', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing with database: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_endpoint():
    """Test the API endpoint for Mailchimp connection"""
    print("\n" + "=" * 60)
    print("TESTING API ENDPOINT")
    print("=" * 60)
    
    try:
        # Test the API endpoint
        response = requests.get("http://localhost:8000/mailchimp/test-connection")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API endpoint responded successfully")
            print(f"Response: {json.dumps(result, indent=2)}")
            return True
        else:
            print(f"❌ API endpoint failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API server. Make sure the server is running on localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Error testing API endpoint: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Mailchimp Service Connection Tests")
    print("=" * 60)
    
    # Test 1: Without database connection
    test1_success = test_mailchimp_without_db()
    
    # Test 2: With database connection
    test2_success = test_mailchimp_with_db()
    
    # Test 3: API endpoint
    test3_success = test_api_endpoint()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Mock mode (no DB): {'✅ PASS' if test1_success else '❌ FAIL'}")
    print(f"Database mode:     {'✅ PASS' if test2_success else '❌ FAIL'}")
    print(f"API endpoint:      {'✅ PASS' if test3_success else '❌ FAIL'}")
    
    if all([test1_success, test2_success, test3_success]):
        print("\n🎉 All tests passed!")
    else:
        print("\n💥 Some tests failed. Check the output above for details.")
        
        # Provide troubleshooting tips
        print("\n🔧 TROUBLESHOOTING TIPS:")
        if not test2_success:
            print("- Database connection failed. Check your SQL Server connection.")
            print("- Make sure the MKT.mailchimp_info table exists and has the API key.")
        if not test3_success:
            print("- API server not running. Start it with: python -m uvicorn app.main:app --reload")
            print("- Check if the server is running on localhost:8000")

if __name__ == "__main__":
    main()
