#!/usr/bin/env python3
"""
Test script to check FastAPI server startup and fix common issues
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

def test_fastapi_import():
    """Test if FastAPI can be imported from the correct location"""
    print("Testing FastAPI import...")
    
    # Add the app directory to path
    app_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app")
    sys.path.insert(0, app_dir)
    
    try:
        from main import app, sql_ai_agent
        print("✓ FastAPI app imported successfully")
        print(f"✓ SQL AI Agent available: {sql_ai_agent is not None}")
        return True
    except ImportError as e:
        print(f"✗ Failed to import FastAPI app: {e}")
        return False
    except Exception as e:
        print(f"✗ Error importing FastAPI app: {e}")
        return False

def test_server_startup():
    """Test if the server can start properly"""
    print("\nTesting FastAPI server startup...")
    
    app_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app")
    
    try:
        # Test uvicorn command
        cmd = [
            sys.executable, "-m", "uvicorn", 
            "main:app", 
            "--host", "0.0.0.0", 
            "--port", "8001",  # Use different port to avoid conflicts
            "--timeout-keep-alive", "30"
        ]
        
        print(f"Running: {' '.join(cmd)}")
        print(f"Working directory: {app_dir}")
        
        # Start server in background
        process = subprocess.Popen(
            cmd,
            cwd=app_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print(f"✓ Server process started with PID: {process.pid}")
        
        # Wait a bit for server to start
        time.sleep(5)
        
        # Check if server is responding
        try:
            response = requests.get("http://localhost:8001/health", timeout=10)
            if response.status_code == 200:
                print("✓ Server is responding to health check")
                return process
            else:
                print(f"✗ Server responded with status: {response.status_code}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"✗ Server not responding: {e}")
            return None
            
    except Exception as e:
        print(f"✗ Error starting server: {e}")
        return None

def test_endpoints(host="localhost", port=8001):
    """Test various endpoints"""
    print(f"\nTesting endpoints on {host}:{port}...")
    
    endpoints = [
        ("/health", "Health check"),
        ("/reports/sql-ai-agent/test", "SQL AI Agent test"),
        ("/dashboard/test", "Dashboard test")
    ]
    
    results = []
    for endpoint, description in endpoints:
        try:
            url = f"http://{host}:{port}{endpoint}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                print(f"✓ {description}: {endpoint}")
                results.append(True)
            else:
                print(f"✗ {description}: {endpoint} (Status: {response.status_code})")
                results.append(False)
                
        except Exception as e:
            print(f"✗ {description}: {endpoint} (Error: {e})")
            results.append(False)
    
    return all(results)

def test_sql_ai_agent_endpoint(host="localhost", port=8001):
    """Test the SQL AI Agent endpoint specifically"""
    print(f"\nTesting SQL AI Agent endpoint on {host}:{port}...")
    
    try:
        url = f"http://{host}:{port}/reports/sql-ai-agent"
        data = {
            "user_input": "count active members by state",
            "execute_query": False
        }
        
        response = requests.post(url, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✓ SQL AI Agent endpoint working")
            print(f"  Generated SQL: {result.get('generated_sql', 'No SQL')}")
            return True
        else:
            print(f"✗ SQL AI Agent endpoint failed: {response.status_code}")
            print(f"  Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error testing SQL AI Agent endpoint: {e}")
        return False

def main():
    """Main test function"""
    print("FastAPI Server Test Suite")
    print("=" * 50)
    
    # Test 1: Import
    import_ok = test_fastapi_import()
    
    if not import_ok:
        print("\n❌ Import failed. Please check the main.py file and dependencies.")
        return False
    
    # Test 2: Server startup
    server_process = test_server_startup()
    
    if not server_process:
        print("\n❌ Server startup failed.")
        return False
    
    try:
        # Test 3: Basic endpoints
        endpoints_ok = test_endpoints()
        
        # Test 4: SQL AI Agent endpoint
        sql_agent_ok = test_sql_ai_agent_endpoint()
        
        # Results
        print("\n" + "=" * 50)
        print("TEST RESULTS")
        print("=" * 50)
        print(f"Import: {'✓' if import_ok else '✗'}")
        print(f"Server Startup: {'✓' if server_process else '✗'}")
        print(f"Basic Endpoints: {'✓' if endpoints_ok else '✗'}")
        print(f"SQL AI Agent: {'✓' if sql_agent_ok else '✗'}")
        
        if all([import_ok, server_process, endpoints_ok, sql_agent_ok]):
            print("\n🎉 All tests passed! FastAPI server is working correctly.")
            print("Server is running on http://localhost:8001")
            print("\nTo start the server manually:")
            print("  cd apps/py-exec/app")
            print("  python -m uvicorn main:app --host 0.0.0.0 --port 8000")
            return True
        else:
            print("\n❌ Some tests failed. Check the errors above.")
            return False
            
    finally:
        # Clean up
        if server_process:
            print(f"\nStopping server (PID: {server_process.pid})...")
            server_process.terminate()
            try:
                server_process.wait(timeout=5)
                print("✓ Server stopped")
            except subprocess.TimeoutExpired:
                print("⚠ Server didn't stop gracefully, killing...")
                server_process.kill()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

