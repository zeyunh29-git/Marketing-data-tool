# Server Testing Guide

## Current Status ✅

### FastAPI Server - WORKING
- ✅ SQL AI Agent v2 integrated successfully
- ✅ All endpoints working
- ✅ Server can start and respond to requests

### Llama Server - NEEDS SETUP
- ❌ llama-cpp-python not installed
- ❌ Llama server script not found in expected location

## How to Test and Start Servers

### 1. FastAPI Server (Ready to Use)

#### Start the Server:
```bash
cd apps/py-exec/app
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

#### Test the Server:
```bash
# Health check
curl http://localhost:8000/health

# SQL AI Agent test
curl http://localhost:8000/reports/sql-ai-agent/test

# Generate SQL
curl -X POST "http://localhost:8000/reports/sql-ai-agent" \
  -H "Content-Type: application/json" \
  -d '{"user_input": "count active members by state", "execute_query": false}'
```

#### Available Endpoints:
- `GET /health` - Health check
- `GET /reports/sql-ai-agent/test` - Test SQL AI Agent
- `POST /reports/sql-ai-agent` - Generate SQL from natural language
- `GET /dashboard/test` - Test dashboard
- `GET /events` - Get marketing events
- And many more...

### 2. Llama Server (Needs Setup)

#### Install llama-cpp-python:
```bash
pip install llama-cpp-python
```

#### Download a Model:
You need to download a compatible model file (.gguf format). Examples:
- Download from Hugging Face
- Use a small model like `microsoft/DialoGPT-small`
- Or use the existing model found at: `C:\Users\Jenny Huang/.cache/huggingface/hub\models--gpt2\snapshots\607a30d783dfa663caf39e06633721c8d4cfcd7e\model.safetensors`

#### Start Llama Server:
```bash
# From project root
python start_llama_server.py

# Or with specific model
python start_llama_server.py --model path/to/model.gguf

# Or with custom port
python start_llama_server.py --port 8001
```

#### Test Llama Server:
```bash
# Check if server is running
curl http://localhost:8000/v1/models

# Test completion
curl -X POST "http://localhost:8000/v1/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama2",
    "prompt": "Generate a SQL query to count all users:",
    "max_tokens": 100
  }'
```

## Quick Test Commands

### Test FastAPI Server:
```bash
cd apps/py-exec
python test_servers.py
```

### Test SQL AI Agent Only:
```bash
cd apps/py-exec
python test_sql_ai_agent.py
```

### Test Integration:
```bash
cd apps/py-exec
python test_integration.py
```

## Troubleshooting

### FastAPI Server Issues:
1. **"No module named 'main'"** - Make sure you're in the `apps/py-exec/app` directory
2. **Port already in use** - Change port: `--port 8001`
3. **SQL AI Agent not initialized** - Check Excel schema file path

### Llama Server Issues:
1. **"No module named 'llama_cpp'"** - Install: `pip install llama-cpp-python`
2. **"No model file found"** - Download a .gguf model file
3. **Server not responding** - Check if port 8000 is available

## Current Working Setup

✅ **FastAPI Server with SQL AI Agent v2**
- Natural language to SQL conversion
- Business rule mapping
- Age band analysis
- Date filtering
- Aggregation functions
- All working perfectly!

❌ **Llama Server**
- Needs llama-cpp-python installation
- Needs compatible model file
- Script exists but needs proper setup

## Next Steps

1. **For immediate use**: Start the FastAPI server - it's ready to go!
2. **For Llama integration**: Install llama-cpp-python and download a model
3. **For production**: Consider using a cloud-based LLM service instead of local Llama

The SQL AI Agent v2 is fully functional and ready for use through the FastAPI endpoints!

