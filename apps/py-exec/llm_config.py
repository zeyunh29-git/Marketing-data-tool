"""
LLM Configuration for SQL Generation
Configure your local LLM integration here
"""

import os
from typing import Optional

class LLMConfig:
    """Configuration for local LLM integration"""
    
    # LLM Provider Settings
    PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # Options: ollama, transformers, openai, anthropic
    
    # Ollama Configuration
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")  # or codellama, mistral, etc.
    
    # Transformers Configuration
    TRANSFORMERS_MODEL = os.getenv("TRANSFORMERS_MODEL", "microsoft/DialoGPT-medium")
    TRANSFORMERS_DEVICE = os.getenv("TRANSFORMERS_DEVICE", "cpu")  # or cuda if available
    
    # OpenAI Configuration (if using OpenAI API)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Anthropic Configuration (if using Claude API)
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-sonnet-20240229")

def get_llm_config() -> LLMConfig:
    """Get LLM configuration"""
    return LLMConfig()

# Example usage and setup instructions
"""
SETUP INSTRUCTIONS:

1. For Ollama (Recommended for local use):
   - Install Ollama: https://ollama.ai/
   - Pull a model: ollama pull llama2
   - Set environment variables:
     export LLM_PROVIDER=ollama
     export OLLAMA_MODEL=llama2

2. For Transformers (Hugging Face):
   - Install transformers: pip install transformers torch
   - Set environment variables:
     export LLM_PROVIDER=transformers
     export TRANSFORMERS_MODEL=microsoft/DialoGPT-medium

3. For OpenAI API:
   - Get API key from OpenAI
   - Set environment variables:
     export LLM_PROVIDER=openai
     export OPENAI_API_KEY=your_api_key_here

4. For Anthropic Claude API:
   - Get API key from Anthropic
   - Set environment variables:
     export LLM_PROVIDER=anthropic
     export ANTHROPIC_API_KEY=your_api_key_here
"""
