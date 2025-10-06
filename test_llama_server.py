#!/usr/bin/env python3
"""
Test script to check if Llama server is starting and working properly
"""

import os
import sys
import time
import requests
import subprocess
import json
from pathlib import Path

def test_llama_cpp_python_installation():
    """Test if llama-cpp-python is installed"""
    print("Testing llama-cpp-python installation...")
    try:
        import llama_cpp
        print("✓ llama-cpp-python is installed")
        print(f"  Version: {llama_cpp.__version__}")
        return True
    except ImportError as e:
        print(f"✗ llama-cpp-python not installed: {e}")
        print("  Install with: pip install llama-cpp-python")
        return False

def test_model_availability():
    """Test if model files are available"""
    print("\nTesting model availability...")
    
    possible_paths = [
        r"F:\python\llama-cpp-python\models",
        r"F:\python\myenv\models",
        r"F:\python\models",
        os.path.expanduser("~/.cache/huggingface/hub"),
        os.path.expanduser("~/models")
    ]
    
    models_found = []
    for search_path in possible_paths:
        if os.path.exists(search_path):
            for root, dirs, files in os.walk(search_path):
                for file in files:
                    if file.endswith((".gguf", ".bin", ".safetensors")):
                        model_path = os.path.join(root, file)
                        models_found.append(model_path)
                        print(f"✓ Found model: {model_path}")
    
    if not models_found:
        print("✗ No model files found")
        print("  You need to download a model first. Examples:")
        print("  - Download from Hugging Face")
        print("  - Use: python -c \"from llama_cpp import Llama; Llama.from_pretrained('microsoft/DialoGPT-medium')\"")
        return False, None
    
    return True, models_found[0]

def test_server_startup():
    """Test if the server can start"""
    print("\nTesting server startup...")
    
    try:
        # Test the start_llama_server.py script
        result = subprocess.run([
            sys.executable, "start_llama_server.py", "--help"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✓ start_llama_server.py script is working")
            return True
        else:
            print(f"✗ start_llama_server.py script failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("✗ start_llama_server.py script timed out")
        return False
    except Exception as e:
        print(f"✗ Error testing server startup: {e}")
        return False

def test_server_connection(host="localhost", port=8000, timeout=30):
    """Test if server is running and responding"""
    print(f"\nTesting server connection on {host}:{port}...")
    
    # Wait for server to start
    print("  Waiting for server to start...")
    for i in range(timeout):
        try:
            response = requests.get(f"http://{host}:{port}/v1/models", timeout=5)
            if response.status_code == 200:
                print("✓ Server is running and responding")
                print(f"  Response: {response.json()}")
                return True
        except requests.exceptions.RequestException:
            pass
        
        time.sleep(1)
        print(f"  Attempt {i+1}/{timeout}...")
    
    print("✗ Server is not responding")
    return False

def test_sql_generation(host="localhost", port=8000):
    """Test SQL generation through the server"""
    print(f"\nTesting SQL generation on {host}:{port}...")
    
    try:
        # Test a simple completion request
        url = f"http://{host}:{port}/v1/completions"
        data = {
            "model": "llama2",
            "prompt": "Generate a SQL query to count all users:",
            "max_tokens": 100,
            "temperature": 0.1
        }
        
        response = requests.post(url, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✓ SQL generation test successful")
            print(f"  Generated: {result.get('choices', [{}])[0].get('text', 'No response')}")
            return True
        else:
            print(f"✗ SQL generation failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error testing SQL generation: {e}")
        return False

def start_server_in_background(model_path=None, host="0.0.0.0", port=8000):
    """Start the server in background for testing"""
    print(f"\nStarting server in background on {host}:{port}...")
    
    try:
        cmd = [sys.executable, "start_llama_server.py"]
        if model_path:
            cmd.extend(["--model", model_path])
        cmd.extend(["--host", host, "--port", str(port)])
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print(f"✓ Server process started with PID: {process.pid}")
        return process
        
    except Exception as e:
        print(f"✗ Failed to start server: {e}")
        return None

def main():
    """Main test function"""
    print("Llama Server Test Suite")
    print("=" * 50)
    
    # Test 1: Installation
    installation_ok = test_llama_cpp_python_installation()
    
    # Test 2: Model availability
    model_ok, model_path = test_model_availability()
    
    # Test 3: Server startup script
    script_ok = test_server_startup()
    
    if not all([installation_ok, model_ok, script_ok]):
        print("\n❌ Prerequisites not met. Please fix the issues above.")
        return False
    
    # Test 4: Start server and test connection
    print(f"\nStarting server with model: {model_path}")
    server_process = start_server_in_background(model_path)
    
    if not server_process:
        print("❌ Failed to start server")
        return False
    
    try:
        # Test 5: Connection
        connection_ok = test_server_connection()
        
        # Test 6: SQL generation
        if connection_ok:
            generation_ok = test_sql_generation()
        else:
            generation_ok = False
        
        # Results
        print("\n" + "=" * 50)
        print("TEST RESULTS")
        print("=" * 50)
        print(f"Installation: {'✓' if installation_ok else '✗'}")
        print(f"Model Available: {'✓' if model_ok else '✗'}")
        print(f"Script Working: {'✓' if script_ok else '✗'}")
        print(f"Server Connection: {'✓' if connection_ok else '✗'}")
        print(f"SQL Generation: {'✓' if generation_ok else '✗'}")
        
        if all([installation_ok, model_ok, script_ok, connection_ok, generation_ok]):
            print("\n🎉 All tests passed! Llama server is working correctly.")
            print(f"Server is running on http://localhost:8000")
            print("You can now use it with your SQL AI Agent.")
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

