#!/usr/bin/env python3
"""
Simple test script to check both Llama server and FastAPI server
"""

import os
import sys
import time
import requests
import subprocess
from pathlib import Path

def test_llama_cpp_python():
    """Test if llama-cpp-python is installed"""
    print("Testing llama-cpp-python installation...")
    try:
        import llama_cpp
        print("✓ llama-cpp-python is installed")
        return True
    except ImportError:
        print("✗ llama-cpp-python not installed")
        print("  Install with: pip install llama-cpp-python")
        return False

def test_fastapi_import():
    """Test FastAPI import"""
    print("\nTesting FastAPI import...")
    try:
        # Add app directory to path
        app_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app")
        sys.path.insert(0, app_dir)
        
        from main import app, sql_ai_agent
        print("✓ FastAPI app imported successfully")
        print(f"✓ SQL AI Agent available: {sql_ai_agent is not None}")
        return True
    except Exception as e:
        print(f"✗ FastAPI import failed: {e}")
        return False

def test_fastapi_server():
    """Test FastAPI server startup"""
    print("\nTesting FastAPI server startup...")
    
    app_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app")
    
    try:
        # Start server
        cmd = [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
        process = subprocess.Popen(cmd, cwd=app_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("✓ Server process started")
        
        # Wait for server to start
        time.sleep(5)
        
        # Test health endpoint
        try:
            response = requests.get("http://localhost:8001/health", timeout=10)
            if response.status_code == 200:
                print("✓ Server is responding")
                
                # Test SQL AI Agent endpoint
                try:
                    sql_response = requests.get("http://localhost:8001/reports/sql-ai-agent/test", timeout=10)
                    if sql_response.status_code == 200:
                        print("✓ SQL AI Agent endpoint working")
                        return True
                    else:
                        print(f"✗ SQL AI Agent endpoint failed: {sql_response.status_code}")
                        return False
                except Exception as e:
                    print(f"✗ SQL AI Agent endpoint error: {e}")
                    return False
            else:
                print(f"✗ Server not responding properly: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Server connection failed: {e}")
            return False
        finally:
            # Clean up
            process.terminate()
            process.wait()
            
    except Exception as e:
        print(f"✗ Server startup failed: {e}")
        return False

def test_llama_server():
    """Test Llama server startup"""
    print("\nTesting Llama server startup...")
    
    try:
        # Check if start_llama_server.py exists
        llama_script = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "start_llama_server.py")
        
        if not os.path.exists(llama_script):
            print("✗ start_llama_server.py not found")
            return False
        
        print("✓ start_llama_server.py found")
        
        # Test the script
        result = subprocess.run([sys.executable, llama_script, "--help"], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✓ start_llama_server.py script is working")
            return True
        else:
            print(f"✗ start_llama_server.py script failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ Llama server test failed: {e}")
        return False

def main():
    """Main test function"""
    print("Server Test Suite")
    print("=" * 40)
    
    # Test results
    llama_cpp_ok = test_llama_cpp_python()
    fastapi_import_ok = test_fastapi_import()
    fastapi_server_ok = test_fastapi_server() if fastapi_import_ok else False
    llama_server_ok = test_llama_server()
    
    # Summary
    print("\n" + "=" * 40)
    print("TEST RESULTS")
    print("=" * 40)
    print(f"llama-cpp-python: {'✓' if llama_cpp_ok else '✗'}")
    print(f"FastAPI Import: {'✓' if fastapi_import_ok else '✗'}")
    print(f"FastAPI Server: {'✓' if fastapi_server_ok else '✗'}")
    print(f"Llama Server Script: {'✓' if llama_server_ok else '✗'}")
    
    if fastapi_server_ok:
        print("\n🎉 FastAPI server is working!")
        print("To start the server:")
        print("  cd apps/py-exec/app")
        print("  python -m uvicorn main:app --host 0.0.0.0 --port 8000")
    
    if llama_cpp_ok and llama_server_ok:
        print("\n🎉 Llama server components are ready!")
        print("To start the Llama server:")
        print("  python start_llama_server.py")
    
    if not llama_cpp_ok:
        print("\n⚠ To use Llama server, install llama-cpp-python:")
        print("  pip install llama-cpp-python")
    
    return fastapi_server_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

