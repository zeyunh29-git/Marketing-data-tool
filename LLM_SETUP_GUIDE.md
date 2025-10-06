# LLM Setup Guide for SQL Agent

## Quick Answer: Do You Need to Reinstall?

**No, you don't need to reinstall your existing LLM!** The system is designed to work with your current setup. Here's how to integrate it:

## Option 1: Use Your Existing LLM (Recommended)

### If you have Ollama installed:
1. **No reinstallation needed** - just configure the system to use it
2. Set environment variables:
   ```bash
   export LLM_PROVIDER=ollama
   export OLLAMA_MODEL=your_model_name  # e.g., llama2, codellama, mistral
   ```
3. Make sure Ollama is running: `ollama serve`

### If you have Transformers/Hugging Face models:
1. **No reinstallation needed** - just install the Python package if missing
2. Install transformers: `pip install transformers torch`
3. Set environment variables:
   ```bash
   export LLM_PROVIDER=transformers
   export TRANSFORMERS_MODEL=your_model_name
   ```

### If you have other LLM setups:
The system supports multiple providers. Check the configuration options below.

## Option 2: Use Rule-Based Fallback (No LLM Required)

If you prefer not to use LLM right now, the system will automatically fall back to rule-based SQL generation, which works well for common queries.

## Configuration Steps

### 1. Identify Your LLM Setup

Run this command to check what you have:
```bash
# Check for Ollama
ollama list

# Check for Transformers
python -c "import transformers; print('Transformers available')"

# Check for OpenAI
python -c "import openai; print('OpenAI available')"
```

### 2. Configure Environment Variables

Create a `.env` file in `apps/py-exec/` or set environment variables:

```bash
# For Ollama (most common for local LLM)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# For Transformers
LLM_PROVIDER=transformers
TRANSFORMERS_MODEL=microsoft/DialoGPT-medium
TRANSFORMERS_DEVICE=cpu

# For OpenAI API
LLM_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# For Anthropic Claude API
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_api_key_here
ANTHROPIC_MODEL=claude-3-sonnet-20240229
```

### 3. Test Your Setup

Run the test script to verify everything works:
```bash
python test_ai_agent.py
```

## Specific LLM Integration Examples

### Ollama Integration
If you have Ollama with a model like `llama2`:
```bash
# Set environment
export LLM_PROVIDER=ollama
export OLLAMA_MODEL=llama2

# Start Ollama (if not running)
ollama serve

# Test the model
ollama run llama2 "Generate a SQL query to select all users"
```

### Transformers Integration
If you have Hugging Face models:
```bash
# Install if needed
pip install transformers torch

# Set environment
export LLM_PROVIDER=transformers
export TRANSFORMERS_MODEL=microsoft/DialoGPT-medium

# Test
python -c "from transformers import pipeline; print('Ready!')"
```

### Custom LLM Integration
If you have a custom LLM setup, you can modify `llm_integration.py` to add your specific integration.

## Troubleshooting

### Common Issues:

1. **"LLM integration not configured"**
   - Set the `LLM_PROVIDER` environment variable
   - Make sure your LLM service is running

2. **"LLM generation failed, falling back to rule-based"**
   - Check your LLM service is accessible
   - Verify the model name is correct
   - Check logs for specific error messages

3. **"ImportError: No module named 'transformers'"**
   - Install transformers: `pip install transformers torch`
   - Or use a different provider like Ollama

4. **"Connection refused" (Ollama)**
   - Start Ollama: `ollama serve`
   - Check the port: `curl http://localhost:11434/api/tags`

### Performance Tips:

1. **For faster responses**: Use smaller models or GPU acceleration
2. **For better accuracy**: Use models specifically trained for code generation
3. **For local privacy**: Stick with local models (Ollama, Transformers)

## Recommended Models for SQL Generation

### Ollama Models:
- `codellama` - Best for code generation
- `llama2` - Good general purpose
- `mistral` - Fast and efficient

### Transformers Models:
- `microsoft/DialoGPT-medium` - Good for conversations
- `microsoft/CodeBERT-base` - Specialized for code
- `Salesforce/codegen-350M-mono` - Code generation

## Next Steps

1. **Test with your existing setup** - The system should work with minimal configuration
2. **Fine-tune if needed** - Adjust the prompt in `llm_integration.py` for better results
3. **Monitor performance** - Check response times and accuracy
4. **Fallback is always available** - Rule-based generation works as backup

The beauty of this setup is that it's **backward compatible** - if your LLM isn't available or fails, it automatically falls back to rule-based generation, so the feature always works!
