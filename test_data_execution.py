#!/usr/bin/env python3
"""
Test script for Data Execution endpoints
Run this script to test the backend API endpoints
"""

import requests
import json
import sys

# Configuration
BASE_URL = "http://localhost:8000"  # Adjust if your FastAPI server runs on different port

def test_categories():
    """Test the categories endpoint"""
    print("Testing GET /data-execution/categories...")
    try:
        response = requests.get(f"{BASE_URL}/data-execution/categories")
        if response.status_code == 200:
            categories = response.json()
            print(f"✅ Success! Found {len(categories)} categories:")
            for cat in categories:
                print(f"  - {cat['event_category']}")
            return categories
        else:
            print(f"❌ Failed with status {response.status_code}: {response.text}")
            return []
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def test_events_by_category(category):
    """Test the events by category endpoint"""
    print(f"\nTesting GET /data-execution/events/{category}...")
    try:
        response = requests.get(f"{BASE_URL}/data-execution/events/{category}")
        if response.status_code == 200:
            events = response.json()
            print(f"✅ Success! Found {len(events)} future events for category '{category}':")
            for event in events:
                start_date = event.get('event_startdate', 'No start date')
                print(f"  - {event['event_name']} (ID: {event['event_Id']}, Start: {start_date})")
            return events
        else:
            print(f"❌ Failed with status {response.status_code}: {response.text}")
            return []
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def test_execute_event(event_id, kind):
    """Test the execute endpoint"""
    print(f"\nTesting POST /data-execution/execute with event_id={event_id}, kind={kind}...")
    try:
        payload = {
            "event_id": event_id,
            "kind": kind
        }
        response = requests.post(f"{BASE_URL}/data-execution/execute", json=payload)
        if response.status_code == 200:
            result = response.json()
            print("✅ Success! Execution completed:")
            print(f"  - Run ID: {result['run_id']}")
            print(f"  - Status: {result['status']}")
            print(f"  - Message: {result['message']}")
            print(f"  - Admin Count: {result['export_counts']['admin_count']}")
            print(f"  - Non-Admin Count: {result['export_counts']['non_admin_count']}")
            print(f"  - Total Count: {result['export_counts']['total_count']}")
            if result['file_paths']['admin_file']:
                print(f"  - Admin File: {result['file_paths']['admin_file']}")
            if result['file_paths']['non_admin_file']:
                print(f"  - Non-Admin File: {result['file_paths']['non_admin_file']}")
            return result
        else:
            print(f"❌ Failed with status {response.status_code}: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def main():
    """Main test function"""
    print("🚀 Testing Data Execution API Endpoints")
    print("=" * 50)
    
    # Test 1: Get categories
    categories = test_categories()
    if not categories:
        print("❌ Cannot proceed without categories")
        sys.exit(1)
    
    # Test 2: Get events for first category
    if categories:
        first_category = categories[0]['event_category']
        events = test_events_by_category(first_category)
        
        # Test 3: Execute event if available
        if events:
            first_event = events[0]
            event_id = first_event['event_Id']
            
            # Test with invite
            test_execute_event(event_id, "invite")
            
            # Test with reminder
            test_execute_event(event_id, "reminder")
            
            # Test with reminder_simple
            test_execute_event(event_id, "reminder_simple")
        else:
            print("⚠️  No future events found for testing execution")
    else:
        print("⚠️  No categories found")
    
    print("\n" + "=" * 50)
    print("🏁 Testing completed!")

if __name__ == "__main__":
    main()
