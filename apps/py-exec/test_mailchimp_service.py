"""
Test script to verify MailchimpService can be initialized without database connection errors
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mailchimp_service import MailchimpService

def test_mailchimp_service_init():
    """Test that MailchimpService can be initialized without database connection"""
    try:
        # Test initialization without database connection
        service = MailchimpService()
        print("✅ MailchimpService initialized successfully without database connection")
        
        # Test that it has mock data
        print(f"API Key: {service.api_key}")
        print(f"Server Prefix: {service.server_prefix}")
        print(f"Base URL: {service.base_url}")
        
        # Test that it can return mock audiences
        audiences = service.get_audiences()
        print(f"✅ Mock audiences returned: {len(audiences)} audiences")
        
        return True
    except Exception as e:
        print(f"❌ Error initializing MailchimpService: {e}")
        return False

if __name__ == "__main__":
    print("Testing MailchimpService initialization...")
    success = test_mailchimp_service_init()
    if success:
        print("🎉 All tests passed!")
    else:
        print("💥 Tests failed!")
