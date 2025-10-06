"""
Simple Mailchimp connection test
Run this to test the Mailchimp service connection
"""

import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mailchimp_service import MailchimpService

def main():
    print("Testing Mailchimp Service Connection...")
    print("-" * 40)
    
    # Test 1: Without database (mock mode)
    print("1. Testing without database connection (mock mode):")
    try:
        service = MailchimpService()
        print(f"   [OK] Service initialized")
        print(f"   API Key: {service.api_key}")
        print(f"   Server Prefix: {service.server_prefix}")
        print(f"   Base URL: {service.base_url}")
        
        # Test connection
        result = service.test_connection()
        print(f"   Connection test: {result}")
        
        # Test audiences
        audiences = service.get_audiences()
        print(f"   Found {len(audiences)} audiences")
        
    except Exception as e:
        print(f"   [ERROR] Error: {e}")
    
    print("\n" + "-" * 40)
    
    # Test 2: With database connection
    print("2. Testing with database connection:")
    try:
        from app.main import cn
        service_with_db = MailchimpService(db_connection_func=cn)
        print(f"   [OK] Service initialized with DB")
        print(f"   API Key: {service_with_db.api_key}")
        print(f"   Server Prefix: {service_with_db.server_prefix}")
        print(f"   Base URL: {service_with_db.base_url}")
        
        # Test connection
        result = service_with_db.test_connection()
        print(f"   Connection test: {result}")
        
        # Test audiences
        audiences = service_with_db.get_audiences()
        print(f"   Found {len(audiences)} audiences")
        
    except Exception as e:
        print(f"   [ERROR] Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
