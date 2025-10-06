@app.post("/reports/ai-generate-sql")
def generate_sql_with_ai(request: AIQueryRequest):
    """Generate SQL query using AI based on user input"""
    try:
        # Get database schema information
        with cn() as c:
            cur = c.cursor()
            
            # Get table structure for marketing_member_details
            cur.execute("""
                SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, CHARACTER_MAXIMUM_LENGTH
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = 'MKT' 
                AND TABLE_NAME = 'marketing_member_details'
                ORDER BY ORDINAL_POSITION
            """)
            columns_info = cur.fetchall()
            
            # Get sample data for context
            cur.execute("SELECT TOP 5 * FROM MKT.marketing_member_details")
            sample_data = cur.fetchall()
            sample_columns = [column[0] for column in cur.description]
            
            # Get available tables
            cur.execute("""
                SELECT TABLE_NAME 
                FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_SCHEMA = 'MKT'
                ORDER BY TABLE_NAME
            """)
            available_tables = [row[0] for row in cur.fetchall()]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get database schema: {str(e)}")
    
    # Create schema context for AI
    schema_context = {
        "tables": available_tables,
        "main_table": "marketing_member_details",
        "columns": [
            {
                "name": col[0],
                "type": col[1],
                "nullable": col[2] == "YES",
                "max_length": col[3]
            } for col in columns_info
        ],
        "sample_data": {
            "columns": sample_columns,
            "rows": [list(row) for row in sample_data]
        }
    }
    
    # Generate SQL using a simple rule-based approach (can be replaced with actual LLM)
    generated_sql = generate_sql_from_input(request.user_input, schema_context)
    
    return {
        "generated_sql": generated_sql,
        "schema_context": schema_context,
        "user_input": request.user_input,
        "category": request.category
    }

def generate_sql_from_input(user_input: str, schema_context: dict) -> str:
    """Generate SQL query based on user input and database schema"""
    
    # Try to use local LLM first, fallback to rule-based if not available
    try:
        return generate_sql_with_llm(user_input, schema_context)
    except Exception as e:
        print(f"LLM generation failed, falling back to rule-based: {e}")
        return generate_sql_rule_based(user_input, schema_context)

def generate_sql_with_llm(user_input: str, schema_context: dict) -> str:
    """Generate SQL using local LLM"""
    try:
        from llm_integration import generate_sql_with_llm as llm_generate
        return llm_generate(user_input, schema_context)
    except ImportError:
        raise Exception("LLM integration module not found. Please install required dependencies.")
    except Exception as e:
        raise Exception(f"LLM generation failed: {str(e)}")

def generate_sql_rule_based(user_input: str, schema_context: dict) -> str:
    """Fallback rule-based SQL generation using schema repository"""
    try:
        from schema_repository import get_schema_repository
        repository = get_schema_repository()
        
        # Get suggested tables
        suggested_tables = repository.suggest_tables_for_query(user_input)
        
        # Find the best table
        best_table = repository._find_best_table_for_query(user_input, suggested_tables)
        table_key = best_table['table_key']
        table_info = best_table['table_info']
        
        # Generate SQL based on the best table
        return generate_sql_for_table(user_input, table_key, table_info)
        
    except Exception as e:
        print(f"Schema repository fallback failed: {e}")
        # Fallback to hardcoded MKT table
        return generate_sql_hardcoded(user_input)

def generate_sql_for_table(user_input: str, table_key: str, table_info: dict) -> str:
    """Generate SQL for a specific table"""
    user_input_lower = user_input.lower()
    schema = table_info['schema']
    table_name = table_info['table_name']
    columns = table_info['columns']
    
    # Get column names
    column_names = [col['column_name'] for col in columns]
    
    # Smart column selection based on query intent
    select_cols = select_relevant_columns(user_input_lower, column_names)
    
    if not select_cols:
        select_cols = column_names[:5]  # Fallback to first 5 columns
    
    # Build WHERE clause
    where_conditions = []
    
    # Add domain-specific filters
    if table_info['business_domain'] == 'member_management':
        # Look for deceased/active columns
        deceased_cols = [col for col in column_names if 'deceased' in col.lower()]
        active_cols = [col for col in column_names if 'active' in col.lower()]
        
        if deceased_cols:
            where_conditions.append(f"{deceased_cols[0]} = 'N'")
        if active_cols:
            where_conditions.append(f"{active_cols[0]} = 1")
    
    # Generate query based on user input
    if "count" in user_input_lower or "how many" in user_input_lower:
        if where_conditions:
            return f"SELECT COUNT(*) as total_count FROM {schema}.{table_name} WHERE {' AND '.join(where_conditions)}"
        else:
            return f"SELECT COUNT(*) as total_count FROM {schema}.{table_name}"
    
    elif "list" in user_input_lower or "show" in user_input_lower or "get" in user_input_lower:
        select_clause = ", ".join(select_cols)
        where_clause = f" WHERE {' AND '.join(where_conditions)}" if where_conditions else ""
        return f"SELECT {select_clause} FROM {schema}.{table_name}{where_clause}"
    
    elif "group" in user_input_lower:
        # Find a good grouping column
        group_cols = [col for col in column_names if any(term in col.lower() for term in ['type', 'category', 'status', 'state', 'gender', 'age'])]
        if group_cols:
            group_col = group_cols[0]
            where_clause = f" WHERE {' AND '.join(where_conditions)}" if where_conditions else ""
            return f"SELECT {group_col}, COUNT(*) as count FROM {schema}.{table_name}{where_clause} GROUP BY {group_col} ORDER BY count DESC"
    
    else:
        # Default query
        select_clause = ", ".join(select_cols)
        where_clause = f" WHERE {' AND '.join(where_conditions)}" if where_conditions else ""
        return f"SELECT {select_clause} FROM {schema}.{table_name}{where_clause}"

def select_relevant_columns(user_input_lower: str, column_names: List[str]) -> List[str]:
    """Intelligently select relevant columns based on query intent"""
    selected_cols = []
    
    # Always include basic identifiers first
    id_cols = [col for col in column_names if any(term in col.lower() for term in ['id', 'number', 'key', 'code'])]
    if id_cols:
        selected_cols.extend(id_cols[:2])  # First 2 ID columns
    
    # Name columns
    name_cols = [col for col in column_names if any(name in col.lower() for name in ['name', 'first', 'last', 'given', 'surname', 'full'])]
    if name_cols:
        selected_cols.extend(name_cols[:2])  # First 2 name columns
    
    # Query-specific column selection
    if any(term in user_input_lower for term in ['web', 'login', 'online', 'digital']):
        web_cols = [col for col in column_names if any(term in col.lower() for term in ['web', 'login', 'online', 'digital', 'internet'])]
        selected_cols.extend(web_cols)
    
    if any(term in user_input_lower for term in ['email', 'contact', 'communication']):
        email_cols = [col for col in column_names if any(term in col.lower() for term in ['email', 'mail', 'contact'])]
        selected_cols.extend(email_cols)
    
    if any(term in user_input_lower for term in ['phone', 'mobile', 'telephone', 'call']):
        phone_cols = [col for col in column_names if any(term in col.lower() for term in ['phone', 'mobile', 'telephone', 'call', 'tel'])]
        selected_cols.extend(phone_cols)
    
    if any(term in user_input_lower for term in ['address', 'location', 'postal', 'street']):
        address_cols = [col for col in column_names if any(term in col.lower() for term in ['address', 'location', 'postal', 'street', 'suburb', 'city', 'state', 'postcode'])]
        selected_cols.extend(address_cols)
    
    if any(term in user_input_lower for term in ['demographic', 'age', 'gender', 'birth', 'dob']):
        demo_cols = [col for col in column_names if any(term in col.lower() for term in ['age', 'gender', 'birth', 'dob', 'demographic', 'sex'])]
        selected_cols.extend(demo_cols)
    
    if any(term in user_input_lower for term in ['balance', 'amount', 'money', 'financial', 'value']):
        financial_cols = [col for col in column_names if any(term in col.lower() for term in ['balance', 'amount', 'money', 'financial', 'value', 'total', 'sum'])]
        selected_cols.extend(financial_cols)
    
    if any(term in user_input_lower for term in ['date', 'time', 'created', 'modified', 'last', 'recent']):
        date_cols = [col for col in column_names if any(term in col.lower() for term in ['date', 'time', 'created', 'modified', 'last', 'recent', 'updated'])]
        selected_cols.extend(date_cols)
    
    if any(term in user_input_lower for term in ['count', 'number', 'total', 'how many']):
        count_cols = [col for col in column_names if any(term in col.lower() for term in ['count', 'number', 'total', 'sum', 'qty', 'quantity'])]
        selected_cols.extend(count_cols)
    
    if any(term in user_input_lower for term in ['status', 'state', 'active', 'inactive']):
        status_cols = [col for col in column_names if any(term in col.lower() for term in ['status', 'state', 'active', 'inactive', 'flag', 'enabled', 'disabled'])]
        selected_cols.extend(status_cols)
    
    if any(term in user_input_lower for term in ['fund', 'investment', 'product']):
        fund_cols = [col for col in column_names if any(term in col.lower() for term in ['fund', 'investment', 'product', 'portfolio', 'asset'])]
        selected_cols.extend(fund_cols)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_cols = []
    for col in selected_cols:
        if col not in seen:
            seen.add(col)
            unique_cols.append(col)
    
    return unique_cols[:10]  # Limit to 10 columns max

def generate_sql_hardcoded(user_input: str) -> str:
    """Hardcoded fallback for MKT.marketing_member_details"""
    user_input_lower = user_input.lower()
    
    if "count" in user_input_lower or "how many" in user_input_lower:
        return "SELECT COUNT(*) as member_count FROM MKT.marketing_member_details WHERE deceased = 'N'"
    elif "list" in user_input_lower or "show" in user_input_lower or "get" in user_input_lower:
        if "email" in user_input_lower:
            return "SELECT member_number, first_name, last_name, email FROM MKT.marketing_member_details WHERE deceased = 'N' AND email IS NOT NULL"
        else:
            return "SELECT member_number, first_name, last_name, email FROM MKT.marketing_member_details WHERE deceased = 'N'"
    else:
        return "SELECT member_number, first_name, last_name, email FROM MKT.marketing_member_details WHERE deceased = 'N'"