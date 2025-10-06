#!/usr/bin/env python3
"""
Start Llama Server for SQL Agent
"""

import os
import sys
import subprocess
import argparse

def find_llama_cpp_python():
    """Find llama-cpp-python installation"""
    possible_paths = [
        r"F:\python\llama-cpp-python",
        r"F:\python\myenv\llama-cpp-python",
        r"C:\python\llama-cpp-python",
        os.path.join(os.path.expanduser("~"), "llama-cpp-python")
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            print(f"Found llama-cpp-python at: {path}")
            return path
    
    print("llama-cpp-python not found in common locations")
    return None

def find_model_file():
    """Find a model file"""
    possible_extensions = [".gguf", ".bin", ".safetensors"]
    search_paths = [
        r"F:\python\llama-cpp-python\models",
        r"F:\python\myenv\models",
        r"C:\Users\%USERNAME%\.cache\huggingface\hub",
        os.path.expanduser("~/.cache/huggingface/hub")
    ]
    
    for search_path in search_paths:
        expanded_path = os.path.expandvars(search_path)
        if os.path.exists(expanded_path):
            for root, dirs, files in os.walk(expanded_path):
                for file in files:
                    if any(file.endswith(ext) for ext in possible_extensions):
                        model_path = os.path.join(root, file)
                        print(f"Found model: {model_path}")
                        return model_path
    
    print("No model file found. You'll need to download a model first.")
    return None

def start_server(model_path=None, host="0.0.0.0", port=8000):
    """Start the llama server"""
    
    # Find llama-cpp-python
    llama_path = find_llama_cpp_python()
    if not llama_path:
        print("Error: llama-cpp-python not found")
        print("Please install it first: pip install llama-cpp-python")
        return False
    
    # Find model if not provided
    if not model_path:
        model_path = find_model_file()
        if not model_path:
            print("Error: No model file found")
            print("Please download a model first, for example:")
            print("  - Download from Hugging Face")
            print("  - Or use: python -c \"from llama_cpp import Llama; Llama.from_pretrained('microsoft/DialoGPT-medium')\"")
            return False
    
    # Start server
    print(f"Starting llama server...")
    print(f"Model: {model_path}")
    print(f"Host: {host}")
    print(f"Port: {port}")
    print("Press Ctrl+C to stop")
    
    try:
        cmd = [
            sys.executable, "-m", "llama_cpp.server",
            "--model", model_path,
            "--host", host,
            "--port", str(port)
        ]
        
        subprocess.run(cmd, cwd=llama_path)
        return True
        
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        return True
    except Exception as e:
        print(f"Error starting server: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Start Llama Server for SQL Agent")
    parser.add_argument("--model", help="Path to model file")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    
    args = parser.parse_args()
    
    print("Llama Server Starter for SQL Agent")
    print("=" * 40)
    
    success = start_server(args.model, args.host, args.port)
    
    if success:
        print("Server started successfully!")
        print(f"API endpoint: http://{args.host}:{args.port}")
        print("You can now use the SQL agent with this server")
    else:
        print("Failed to start server")

if __name__ == "__main__":
    main()
