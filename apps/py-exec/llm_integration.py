"""
LLM Integration Module for SQL Generation
Supports multiple LLM providers with fallback mechanisms
"""

import requests
import json
import os
from typing import Optional, Dict, Any
from llm_config import get_llm_config

class LLMGenerator:
    """LLM-based SQL query generator"""
    
    def __init__(self):
        self.config = get_llm_config()
        self.provider = self.config.PROVIDER.lower()
    
    def generate_sql(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Generate SQL query using configured LLM provider"""
        
        if self.provider == "ollama":
            return self._generate_with_ollama(user_input, schema_context)
        elif self.provider == "transformers":
            return self._generate_with_transformers(user_input, schema_context)
        elif self.provider == "openai":
            return self._generate_with_openai(user_input, schema_context)
        elif self.provider == "anthropic":
            return self._generate_with_anthropic(user_input, schema_context)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    def _generate_with_ollama(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Generate SQL using Ollama or llama-cpp-python server"""
        try:
            # Create a comprehensive prompt for SQL generation
            prompt = self._create_sql_prompt(user_input, schema_context)
            
            # Try llama-cpp-python server first (OpenAI-compatible API)
            try:
                response = requests.post(
                    f"{self.config.OLLAMA_BASE_URL}/v1/chat/completions",
                    json={
                        "model": self.config.OLLAMA_MODEL,
                        "messages": [
                            {"role": "system", "content": "You are a SQL expert. Generate only valid SQL queries."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.1,
                        "max_tokens": 500
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    sql_query = result["choices"][0]["message"]["content"].strip()
                    return self._extract_sql_from_response(sql_query)
                    
            except Exception as e:
                print(f"OpenAI-compatible API failed, trying Ollama format: {e}")
            
            # Fallback to Ollama format
            response = requests.post(
                f"{self.config.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": self.config.OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,  # Low temperature for more consistent SQL
                        "top_p": 0.9,
                        "max_tokens": 500
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                sql_query = result.get("response", "").strip()
                return self._extract_sql_from_response(sql_query)
            else:
                raise Exception(f"API error: {response.status_code}")
                
        except Exception as e:
            raise Exception(f"Ollama/llama-cpp-python generation failed: {str(e)}")
    
    def _generate_with_transformers(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Generate SQL using Transformers (Hugging Face)"""
        try:
            from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
            
            # Load model and tokenizer
            model_name = self.config.TRANSFORMERS_MODEL
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForCausalLM.from_pretrained(model_name)
            
            # Create pipeline
            generator = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                device=self.config.TRANSFORMERS_DEVICE
            )
            
            # Create prompt
            prompt = self._create_sql_prompt(user_input, schema_context)
            
            # Generate response
            result = generator(
                prompt,
                max_length=len(prompt.split()) + 100,
                num_return_sequences=1,
                temperature=0.1,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id
            )
            
            sql_query = result[0]["generated_text"][len(prompt):].strip()
            return self._extract_sql_from_response(sql_query)
            
        except Exception as e:
            raise Exception(f"Transformers generation failed: {str(e)}")
    
    def _generate_with_openai(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Generate SQL using OpenAI API"""
        try:
            import openai
            
            if not self.config.OPENAI_API_KEY:
                raise Exception("OpenAI API key not configured")
            
            openai.api_key = self.config.OPENAI_API_KEY
            
            prompt = self._create_sql_prompt(user_input, schema_context)
            
            response = openai.ChatCompletion.create(
                model=self.config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a SQL expert. Generate only valid SQL queries."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.1
            )
            
            sql_query = response.choices[0].message.content.strip()
            return self._extract_sql_from_response(sql_query)
            
        except Exception as e:
            raise Exception(f"OpenAI generation failed: {str(e)}")
    
    def _generate_with_anthropic(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Generate SQL using Anthropic Claude API"""
        try:
            import anthropic
            
            if not self.config.ANTHROPIC_API_KEY:
                raise Exception("Anthropic API key not configured")
            
            client = anthropic.Anthropic(api_key=self.config.ANTHROPIC_API_KEY)
            
            prompt = self._create_sql_prompt(user_input, schema_context)
            
            response = client.messages.create(
                model=self.config.ANTHROPIC_MODEL,
                max_tokens=500,
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            sql_query = response.content[0].text.strip()
            return self._extract_sql_from_response(sql_query)
            
        except Exception as e:
            raise Exception(f"Anthropic generation failed: {str(e)}")
    
    def _create_sql_prompt(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Create a comprehensive prompt for SQL generation using schema repository"""
        
        try:
            from schema_repository import get_schema_repository
            repository = get_schema_repository()
            return repository.create_enhanced_prompt(user_input, schema_context)
        except ImportError:
            # Fallback to basic prompt if repository not available
            return self._create_basic_prompt(user_input, schema_context)
    
    def _create_basic_prompt(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Create a basic prompt as fallback"""
        
        # Get available columns
        columns = schema_context.get("columns", [])
        column_names = [col["name"] for col in columns[:20]]  # Limit to first 20 columns
        
        # Get sample data for context
        sample_data = schema_context.get("sample_data", {})
        sample_columns = sample_data.get("columns", [])[:10]  # Limit sample columns
        
        prompt = f"""
You are a SQL expert. Generate a valid SQL Server query based on the user's request.

User Request: "{user_input}"

Database Schema:
- Main Table: MKT.marketing_member_details
- Available Columns: {', '.join(column_names)}
- Sample Columns: {', '.join(sample_columns)}

Important Rules:
1. Always use the MKT.marketing_member_details table
2. Use proper SQL Server syntax
3. Include WHERE deceased = 'N' to exclude deceased members
4. Use square brackets for column names with spaces: [Column Name]
5. Return only the SQL query, no explanations
6. Use TOP 1000 for large result sets
7. Be specific with column selections, avoid SELECT *

Generate SQL query:
"""
        return prompt.strip()
    
    def _extract_sql_from_response(self, response: str) -> str:
        """Extract SQL query from LLM response"""
        # Remove markdown code blocks if present
        if "```sql" in response:
            response = response.split("```sql")[1].split("```")[0]
        elif "```" in response:
            response = response.split("```")[1].split("```")[0]
        
        # Clean up the response
        lines = response.strip().split('\n')
        sql_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#') and not line.startswith('--'):
                sql_lines.append(line)
        
        return ' '.join(sql_lines).strip()

# Global instance
llm_generator = LLMGenerator()

def generate_sql_with_llm(user_input: str, schema_context: Dict[str, Any]) -> str:
    """Convenience function to generate SQL using LLM"""
    return llm_generator.generate_sql(user_input, schema_context)
