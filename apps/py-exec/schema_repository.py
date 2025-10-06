"""
Schema Repository for AI SQL Generation
"""

import json
import os
from typing import Dict, List, Any, Optional

class SchemaRepository:
    """Repository for database schema and business terminology"""
    
    def __init__(self, repository_path: str = "ai_schema_repository.json"):
        self.repository_path = repository_path
        self.repository = self._load_repository()
    
    def _load_repository(self) -> Dict[str, Any]:
        """Load the schema repository from JSON file"""
        try:
            # Try to load from current directory first
            if os.path.exists(self.repository_path):
                with open(self.repository_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            
            # Try to load from parent directory
            parent_path = os.path.join("..", self.repository_path)
            if os.path.exists(parent_path):
                with open(parent_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            
            # Return empty repository if not found
            print(f"Warning: Schema repository not found at {self.repository_path}")
            return self._create_empty_repository()
            
        except Exception as e:
            print(f"Error loading schema repository: {e}")
            return self._create_empty_repository()
    
    def _create_empty_repository(self) -> Dict[str, Any]:
        """Create an empty repository as fallback"""
        return {
            'metadata': {'total_tables': 0, 'total_columns': 0},
            'tables': {},
            'business_terminology': {
                'member_terms': ['member', 'user', 'person', 'identity'],
                'fund_terms': ['fund', 'investment', 'product'],
                'system_terms': ['task', 'workflow', 'process']
            },
            'query_templates': {},
            'validation_rules': {}
        }
    
    def get_table_info(self, table_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific table"""
        for table_key, table_info in self.repository['tables'].items():
            if table_name.lower() in table_key.lower():
                return table_info
        return None
    
    def find_tables_by_domain(self, domain: str) -> List[Dict[str, Any]]:
        """Find tables by business domain"""
        domain_tables = []
        for table_key, table_info in self.repository['tables'].items():
            if table_info.get('business_domain') == domain:
                domain_tables.append({
                    'table_key': table_key,
                    'table_info': table_info
                })
        return domain_tables
    
    def find_tables_by_keywords(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """Find tables that match given keywords"""
        matching_tables = []
        keywords_lower = [kw.lower() for kw in keywords]
        
        for table_key, table_info in self.repository['tables'].items():
            table_name_lower = table_info['table_name'].lower()
            table_key_lower = table_key.lower()
            
            # Check if any keyword matches the table name or key
            for keyword in keywords_lower:
                if (keyword in table_name_lower or 
                    keyword in table_key_lower or
                    any(keyword in col['column_name'].lower() for col in table_info.get('columns', []))):
                    matching_tables.append({
                        'table_key': table_key,
                        'table_info': table_info,
                        'score': 30  # Lower priority for keyword matches
                    })
                    break  # Only add once per table
        
        return matching_tables
    
    def get_business_terminology(self) -> Dict[str, List[str]]:
        """Get business terminology mapping"""
        return self.repository.get('business_terminology', {})
    
    def get_query_templates(self) -> Dict[str, Any]:
        """Get query templates"""
        return self.repository.get('query_templates', {})
    
    def get_validation_rules(self) -> Dict[str, Any]:
        """Get validation rules"""
        return self.repository.get('validation_rules', {})
    
    def suggest_tables_for_query(self, user_input: str) -> List[Dict[str, Any]]:
        """Suggest relevant tables based on user input"""
        user_input_lower = user_input.lower()
        suggestions = []
        
        # Direct table name matching first
        for table_key, table_info in self.repository['tables'].items():
            table_name_lower = table_info['table_name'].lower()
            table_key_lower = table_key.lower()
            
            # Check for exact matches in user input
            if table_name_lower in user_input_lower or table_key_lower in user_input_lower:
                suggestions.append({
                    'table_key': table_key,
                    'table_info': table_info,
                    'score': 100  # Highest priority for exact matches
                })
        
        # If no exact matches, use terminology-based matching
        if not suggestions:
            terminology = self.get_business_terminology()
            
            # Find matching terms
            matching_terms = []
            for category, terms in terminology.items():
                for term in terms:
                    if term.lower() in user_input_lower:
                        matching_terms.append((category, term))
            
            # Find tables that match the terms
            for category, term in matching_terms:
                tables = self.find_tables_by_keywords([term])
                for table in tables:
                    table['score'] = 50  # Medium priority for term matches
                suggestions.extend(tables)
        
        # Remove duplicates and sort by score
        seen = set()
        unique_suggestions = []
        for suggestion in suggestions:
            table_key = suggestion['table_key']
            if table_key not in seen:
                seen.add(table_key)
                unique_suggestions.append(suggestion)
        
        # Sort by score (highest first)
        unique_suggestions.sort(key=lambda x: x.get('score', 0), reverse=True)
        
        return unique_suggestions[:5]  # Return top 5 suggestions
    
    def get_table_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """Get columns for a specific table"""
        table_info = self.get_table_info(table_name)
        if table_info:
            return table_info.get('columns', [])
        return []
    
    def get_common_queries(self, table_name: str) -> List[str]:
        """Get common queries for a specific table"""
        table_info = self.get_table_info(table_name)
        if table_info:
            return table_info.get('common_queries', [])
        return []
    
    def create_enhanced_prompt(self, user_input: str, schema_context: Dict[str, Any]) -> str:
        """Create an enhanced prompt using the schema repository"""
        
        # Get relevant tables
        suggested_tables = self.suggest_tables_for_query(user_input)
        
        # Get business terminology
        terminology = self.get_business_terminology()
        
        # Find the best table to use
        best_table = self._find_best_table_for_query(user_input, suggested_tables)
        
        # Create enhanced prompt
        prompt = f"""
You are a SQL expert specializing in this database. Generate a valid SQL Server query based on the user's request.

User Request: "{user_input}"

RECOMMENDED TABLE: {best_table['table_key']} ({best_table['table_info']['column_count']} columns)
- Schema: {best_table['table_info']['schema']}
- Business Domain: {best_table['table_info']['business_domain']}
- Common Queries: {', '.join(best_table['table_info']['common_queries'][:3])}

Available Columns in Recommended Table:
{self._format_table_columns(best_table['table_info']['columns'][:15])}

Other Relevant Tables:
"""
        
        # Add other suggested tables
        for suggestion in suggested_tables[:3]:  # Limit to top 3
            if suggestion['table_key'] != best_table['table_key']:
                table_info = suggestion['table_info']
                prompt += f"- {suggestion['table_key']} ({table_info['column_count']} columns) - {table_info['business_domain']}\n"
        
        # Add business terminology
        prompt += f"""
Business Terminology:
- Member terms: {', '.join(terminology.get('member_terms', [])[:10])}
- Fund terms: {', '.join(terminology.get('fund_terms', [])[:10])}
- System terms: {', '.join(terminology.get('system_terms', [])[:10])}

Query Templates Available:
"""
        
        # Add query templates
        templates = self.get_query_templates()
        for category, template_group in templates.items():
            prompt += f"- {category}: {list(template_group.keys())[:3]}\n"
        
        prompt += f"""
Important Rules:
1. Use the recommended table: {best_table['table_key']}
2. Use proper SQL Server syntax with schema prefix: {best_table['table_info']['schema']}.{best_table['table_info']['table_name']}
3. Include appropriate WHERE clauses based on the table's business domain
4. Use square brackets for column names with spaces: [Column Name]
5. Return only the SQL query, no explanations
6. Use TOP 1000 for large result sets
7. Be specific with column selections, avoid SELECT *

Generate SQL query:
"""
        
        return prompt.strip()
    
    def _find_best_table_for_query(self, user_input: str, suggested_tables: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Find the best table to use for the query"""
        user_input_lower = user_input.lower()
        
        # If no suggestions, use a default member table
        if not suggested_tables:
            # Look for any member-related table
            member_tables = [t for t in self.repository['tables'].items() if 'member' in t[0].lower()]
            if member_tables:
                table_key, table_info = member_tables[0]
                return {'table_key': table_key, 'table_info': table_info}
        
        # Score tables based on relevance
        scored_tables = []
        for suggestion in suggested_tables:
            score = 0
            table_name = suggestion['table_info']['table_name'].lower()
            table_key = suggestion['table_key'].lower()
            
            # Higher score for exact matches
            if 'memberdata' in user_input_lower and 'memberdata' in table_key:
                score += 100
            if 'member' in user_input_lower and 'member' in table_key:
                score += 50
            if 'contact' in user_input_lower and 'contact' in table_key:
                score += 30
            if 'demographic' in user_input_lower and 'dem' in table_key:
                score += 30
            if 'investment' in user_input_lower and 'investment' in table_key:
                score += 30
            if 'fund' in user_input_lower and 'fund' in table_key:
                score += 20
            
            # Prefer tables with more columns (more complete data)
            score += suggestion['table_info']['column_count'] * 0.1
            
            scored_tables.append((score, suggestion))
        
        # Return the highest scored table
        if scored_tables:
            scored_tables.sort(key=lambda x: x[0], reverse=True)
            return scored_tables[0][1]
        
        # Fallback to first suggestion
        return suggested_tables[0] if suggested_tables else {'table_key': 'dbo.User', 'table_info': {'schema': 'dbo', 'table_name': 'User', 'column_count': 0, 'columns': [], 'business_domain': 'member_management', 'common_queries': []}}
    
    def _format_table_columns(self, columns: List[Dict[str, Any]]) -> str:
        """Format table columns for display"""
        if not columns:
            return "No columns available"
        
        formatted = []
        for col in columns:
            col_name = col.get('column_name', 'unknown')
            data_type = col.get('data_type', 'unknown')
            nullable = "NULL" if col.get('is_nullable', 0) else "NOT NULL"
            formatted.append(f"  - {col_name} ({data_type}, {nullable})")
        
        return '\n'.join(formatted)

# Global instance
schema_repository = SchemaRepository()

def get_schema_repository() -> SchemaRepository:
    """Get the global schema repository instance"""
    return schema_repository
