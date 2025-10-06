"""
Configuration for Llama Server with SQL Agent
"""

import os

# Llama Server Configuration
LLAMA_SERVER_CONFIG = {
    # Server settings
    "host": "0.0.0.0",
    "port": 8000,
    
    # Model settings
    "model_path": None,  # Will be auto-detected
    "n_ctx": 2048,  # Context length
    "n_gpu_layers": 0,  # Set to -1 for all layers on GPU, 0 for CPU only
    
    # Generation settings
    "temperature": 0.1,  # Low temperature for consistent SQL
    "top_p": 0.9,
    "max_tokens": 500,
    
    # API settings
    "api_base": "http://localhost:8000",
    "api_key": "not-needed-for-local"
}

def get_llama_config():
    """Get llama server configuration"""
    config = LLAMA_SERVER_CONFIG.copy()
    
    # Auto-detect model path
    if not config["model_path"]:
        config["model_path"] = find_model_file()
    
    return config

def find_model_file():
    """Find a suitable model file"""
    possible_paths = [
        r"F:\python\llama-cpp-python\models",
        r"F:\python\myenv\models",
        r"F:\python\models",
        os.path.expanduser("~/.cache/huggingface/hub"),
        os.path.expanduser("~/models")
    ]
    
    for search_path in possible_paths:
        if os.path.exists(search_path):
            for root, dirs, files in os.walk(search_path):
                for file in files:
                    if file.endswith(".gguf"):
                        return os.path.join(root, file)
    
    return None

# Quick start commands
QUICK_START_COMMANDS = {
    "start_server": "python start_llama_server.py",
    "start_with_model": "python start_llama_server.py --model path/to/model.gguf",
    "start_custom_port": "python start_llama_server.py --port 8001",
    "test_connection": "curl http://localhost:8000/v1/models",
    "test_sql_generation": "python test_llm_setup.py"
}

if __name__ == "__main__":
    print("Llama Server Configuration")
    print("=" * 30)
    print(f"Host: {LLAMA_SERVER_CONFIG['host']}")
    print(f"Port: {LLAMA_SERVER_CONFIG['port']}")
    print(f"Model: {get_llama_config()['model_path'] or 'Not found'}")
    print()
    print("Quick Start Commands:")
    for name, cmd in QUICK_START_COMMANDS.items():
        print(f"  {name}: {cmd}")
