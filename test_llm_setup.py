#!/usr/bin/env python3
"""
Test script to verify LLM setup for SQL generation
"""

import os
import sys
import requests
import json

def test_ollama():
    """Test Ollama connection"""
    try:
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        model = os.getenv("OLLAMA_MODEL", "llama2")
        
        print(f"Testing Ollama at {base_url} with model {model}...")
        
        # Test if Ollama is running
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m["name"] for m in models]
            print(f"✅ Ollama is running. Available models: {model_names}")
            
            if any(model in name for name in model_names):
                print(f"✅ Model {model} is available")
                return True
            else:
                print(f"❌ Model {model} not found. Available: {model_names}")
                return False
        else:
            print(f"❌ Ollama not responding: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama. Is it running? Try: ollama serve")
        return False
    except Exception as e:
        print(f"❌ Ollama test failed: {e}")
        return False

def test_transformers():
    """Test Transformers availability"""
    try:
        import transformers
        import torch
        
        model_name = os.getenv("TRANSFORMERS_MODEL", "microsoft/DialoGPT-medium")
        device = os.getenv("TRANSFORMERS_DEVICE", "cpu")
        
        print(f"Testing Transformers with model {model_name} on {device}...")
        
        # Test model loading
        from transformers import AutoTokenizer, AutoModelForCausalLM
        
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name)
        
        print(f"✅ Transformers working. Model: {model_name}")
        print(f"✅ Device: {device}")
        print(f"✅ Tokenizer vocab size: {tokenizer.vocab_size}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Transformers not installed: {e}")
        print("Install with: pip install transformers torch")
        return False
    except Exception as e:
        print(f"❌ Transformers test failed: {e}")
        return False

def test_openai():
    """Test OpenAI API"""
    try:
        import openai
        
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        
        if not api_key:
            print("❌ OpenAI API key not set. Set OPENAI_API_KEY environment variable.")
            return False
        
        print(f"Testing OpenAI API with model {model}...")
        
        openai.api_key = api_key
        
        # Test API call
        response = openai.ChatCompletion.create(
            model=model,
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        
        print("✅ OpenAI API working")
        return True
        
    except ImportError:
        print("❌ OpenAI package not installed. Install with: pip install openai")
        return False
    except Exception as e:
        print(f"❌ OpenAI test failed: {e}")
        return False

def test_anthropic():
    """Test Anthropic API"""
    try:
        import anthropic
        
        api_key = os.getenv("ANTHROPIC_API_KEY")
        model = os.getenv("ANTHROPIC_MODEL", "claude-3-sonnet-20240229")
        
        if not api_key:
            print("❌ Anthropic API key not set. Set ANTHROPIC_API_KEY environment variable.")
            return False
        
        print(f"Testing Anthropic API with model {model}...")
        
        client = anthropic.Anthropic(api_key=api_key)
        
        # Test API call
        response = client.messages.create(
            model=model,
            max_tokens=10,
            messages=[{"role": "user", "content": "Hello"}]
        )
        
        print("✅ Anthropic API working")
        return True
        
    except ImportError:
        print("❌ Anthropic package not installed. Install with: pip install anthropic")
        return False
    except Exception as e:
        print(f"❌ Anthropic test failed: {e}")
        return False

def test_sql_generation():
    """Test actual SQL generation"""
    try:
        # Import the LLM integration
        sys.path.append('apps/py-exec')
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
        
        print("Testing SQL generation...")
        sql = generate_sql_with_llm(user_input, schema_context)
        print(f"✅ Generated SQL: {sql}")
        return True
        
    except Exception as e:
        print(f"❌ SQL generation test failed: {e}")
        return False

def main():
    """Main test function"""
    print("LLM Setup Test")
    print("=" * 50)
    
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()
    print(f"Configured provider: {provider}")
    print()
    
    success = False
    
    if provider == "ollama":
        success = test_ollama()
    elif provider == "transformers":
        success = test_transformers()
    elif provider == "openai":
        success = test_openai()
    elif provider == "anthropic":
        success = test_anthropic()
    else:
        print(f"❌ Unknown provider: {provider}")
        print("Supported providers: ollama, transformers, openai, anthropic")
        return
    
    if success:
        print()
        print("Testing SQL generation...")
        test_sql_generation()
    
    print()
    print("=" * 50)
    if success:
        print("✅ LLM setup is working!")
    else:
        print("❌ LLM setup needs attention.")
        print("Check the error messages above and refer to LLM_SETUP_GUIDE.md")

if __name__ == "__main__":
    main()
