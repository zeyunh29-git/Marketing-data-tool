#!/usr/bin/env python3
"""
Simple AI Schema Repository Creator
"""

import pandas as pd
import json
import os

def create_simple_ai_repository():
    """Create a simple but effective AI repository"""
    print("Creating Simple AI Schema Repository...")
    print("=" * 50)
    
    # Load the Excel files
    print("Loading Excel files...")
    
    # Load BISQL3_SF.xlsx
    sf_objects = pd.read_excel('BISQL3_SF.xlsx', sheet_name='Object')
    sf_columns = pd.read_excel('BISQL3_SF.xlsx', sheet_name='column')
    
    # Load BISQL3 DB Object List.xlsx
    db_objects = pd.read_excel('BISQL3 DB Object List.xlsx', sheet_name='Object')
    db_columns = pd.read_excel('BISQL3 DB Object List.xlsx', sheet_name='Columns')
    
    print(f"Loaded {len(sf_objects)} objects from BISQL3_SF")
    print(f"Loaded {len(sf_columns)} columns from BISQL3_SF")
    print(f"Loaded {len(db_objects)} objects from BISQL3 DB Object List")
    print(f"Loaded {len(db_columns)} columns from BISQL3 DB Object List")
    
    # Create the repository
    repository = {
        'metadata': {
            'created_at': pd.Timestamp.now().isoformat(),
            'total_tables': len(sf_objects) + len(db_objects),
            'total_columns': len(sf_columns) + len(db_columns),
            'description': 'AI Schema Repository for SQL Generation'
        },
        'tables': {},
        'business_terminology': {
            'member_terms': [
                'member', 'member_number', 'member_id', 'member_no', 'identity_id',
                'first_name', 'last_name', 'given_name', 'surname', 'name',
                'email', 'phone', 'address', 'contact', 'demographics',
                'age', 'gender', 'dob', 'date_of_birth', 'birthdate',
                'balance', 'amount', 'value', 'financial', 'money',
                'status', 'active', 'inactive', 'deceased', 'exited',
                'fund', 'sub_fund', 'fund_id', 'fund_product_id',
                'date', 'created', 'modified', 'effective', 'expiry'
            ],
            'fund_terms': [
                'fund', 'investment', 'product', 'price', 'performance',
                'return', 'yield', 'rate', 'percentage', 'allocation',
                'strategy', 'option', 'choice', 'selection'
            ],
            'system_terms': [
                'task', 'workflow', 'process', 'status', 'state',
                'admin', 'system', 'config', 'setting', 'parameter',
                'log', 'audit', 'history', 'tracking', 'monitoring'
            ]
        },
        'query_templates': {
            'member_queries': {
                'find_member': "SELECT * FROM {schema}.{table} WHERE member_number = ?",
                'member_contact': "SELECT member_number, first_name, last_name, email, phone FROM {schema}.{table} WHERE member_number = ?",
                'member_by_fund': "SELECT * FROM {schema}.{table} WHERE fund_id = ?",
                'member_demographics': "SELECT member_number, first_name, last_name, age, gender, dob FROM {schema}.{table} WHERE member_number = ?",
                'active_members': "SELECT * FROM {schema}.{table} WHERE active = 1 AND deceased = 'N'",
                'member_balance': "SELECT member_number, first_name, last_name, balance FROM {schema}.{table} WHERE balance > ?"
            },
            'fund_queries': {
                'fund_products': "SELECT * FROM {schema}.{table} WHERE fund_type = ?",
                'fund_performance': "SELECT * FROM {schema}.{table} WHERE fund_id = ? AND date >= ?",
                'fund_members_count': "SELECT COUNT(*) as member_count FROM {schema}.{table} WHERE fund_id = ?",
                'investment_options': "SELECT * FROM {schema}.{table} WHERE status = 'active'"
            },
            'reporting_queries': {
                'summary_by_field': "SELECT {field}, COUNT(*) as count FROM {schema}.{table} GROUP BY {field}",
                'date_range': "SELECT * FROM {schema}.{table} WHERE {date_field} BETWEEN ? AND ?",
                'top_records': "SELECT TOP {limit} * FROM {schema}.{table} ORDER BY {order_field} DESC",
                'count_all': "SELECT COUNT(*) as total_count FROM {schema}.{table}"
            }
        },
        'validation_rules': {
            'member_tables': {
                'required_filters': ['deceased = N', 'active = 1'],
                'common_columns': ['member_number', 'first_name', 'last_name', 'email'],
                'date_columns': ['created_date', 'modified_date', 'effective_date']
            },
            'fund_tables': {
                'required_filters': ['effective_date <= GETDATE()'],
                'common_columns': ['fund_id', 'fund_name', 'fund_type'],
                'date_columns': ['effective_date', 'expiry_date']
            },
            'investment_tables': {
                'required_filters': ['status = active'],
                'common_columns': ['investment_id', 'product_id', 'price'],
                'date_columns': ['price_date', 'effective_date']
            }
        },
        'common_patterns': {
            'member_lookup': "Find member by {criteria}",
            'fund_analysis': "Analyze fund {metric}",
            'demographic_report': "Report on member {demographic}",
            'financial_summary': "Summary of {financial_metric}",
            'date_filtered': "Data for {date_range}",
            'count_analysis': "Count of {entity} by {grouping}"
        }
    }
    
    # Process tables from BISQL3_SF
    print("\nProcessing BISQL3_SF tables...")
    for _, obj in sf_objects.iterrows():
        schema_name = str(obj['schema_name'])
        object_name = str(obj['object_name'])
        object_type = str(obj['object_type'])
        
        # Get columns for this table
        table_columns = sf_columns[
            (sf_columns['schema_name'] == schema_name) & 
            (sf_columns['object_name'] == object_name)
        ]
        
        table_key = f"{schema_name}.{object_name}"
        repository['tables'][table_key] = {
            'schema': schema_name,
            'table_name': object_name,
            'object_type': object_type,
            'column_count': len(table_columns),
            'columns': table_columns[['column_name', 'data_type', 'is_nullable']].to_dict('records'),
            'business_domain': infer_domain(object_name),
            'common_queries': get_common_queries(object_name, table_columns)
        }
    
    # Process tables from BISQL3 DB Object List
    print("Processing BISQL3 DB Object List tables...")
    for _, obj in db_objects.iterrows():
        schema_name = str(obj['schema_name'])
        object_name = str(obj['object_name'])
        object_type = str(obj['object_type'])
        
        # Get columns for this table
        table_columns = db_columns[
            (db_columns['schema_name'] == schema_name) & 
            (db_columns['object_name'] == object_name)
        ]
        
        table_key = f"{schema_name}.{object_name}"
        repository['tables'][table_key] = {
            'schema': schema_name,
            'table_name': object_name,
            'object_type': object_type,
            'column_count': len(table_columns),
            'columns': table_columns[['column_name', 'data_type', 'is_nullable']].to_dict('records'),
            'business_domain': infer_domain(object_name),
            'common_queries': get_common_queries(object_name, table_columns)
        }
    
    return repository

def infer_domain(table_name):
    """Infer business domain from table name"""
    table_lower = table_name.lower()
    
    if any(keyword in table_lower for keyword in ['member', 'user', 'person', 'identity']):
        return 'member_management'
    elif any(keyword in table_lower for keyword in ['fund', 'investment', 'product', 'price']):
        return 'investment_management'
    elif any(keyword in table_lower for keyword in ['task', 'workflow', 'process']):
        return 'workflow_management'
    elif any(keyword in table_lower for keyword in ['admin', 'system', 'config']):
        return 'system_administration'
    elif any(keyword in table_lower for keyword in ['report', 'analytics', 'dashboard']):
        return 'reporting_analytics'
    else:
        return 'general'

def get_common_queries(table_name, columns):
    """Get common query patterns for a table"""
    table_lower = table_name.lower()
    column_names = [str(col).lower() for col in columns['column_name']]
    
    queries = []
    
    # Member-related queries
    if 'member' in table_lower or any('member' in col for col in column_names):
        queries.extend([
            "Find member by member number",
            "Get member contact information",
            "List members by fund",
            "Get member demographics",
            "Find active members",
            "Get member balance information"
        ])
    
    # Fund-related queries
    if 'fund' in table_lower or any('fund' in col for col in column_names):
        queries.extend([
            "List fund products",
            "Get fund performance",
            "Count fund members",
            "Get investment options"
        ])
    
    # Investment-related queries
    if 'investment' in table_lower or any('investment' in col for col in column_names):
        queries.extend([
            "Get investment performance",
            "List investment options",
            "Get price history",
            "Calculate returns"
        ])
    
    # General queries
    queries.extend([
        "Count all records",
        "Get recent records",
        "Filter by date range",
        "Group by category",
        "Get top records"
    ])
    
    return queries[:10]  # Limit to 10 most relevant

def main():
    """Main function"""
    try:
        # Create repository
        repository = create_simple_ai_repository()
        
        # Save to JSON
        with open('ai_schema_repository.json', 'w', encoding='utf-8') as f:
            json.dump(repository, f, indent=2, default=str)
        
        print(f"\n✅ AI Schema Repository created successfully!")
        print(f"📁 Saved to: ai_schema_repository.json")
        print(f"📊 Contains {len(repository['tables'])} tables")
        print(f"📊 Contains {repository['metadata']['total_columns']} columns")
        
        # Show sample tables
        print(f"\n📋 Sample tables:")
        for i, (table_key, table_info) in enumerate(list(repository['tables'].items())[:10]):
            print(f"  {i+1}. {table_key} ({table_info['column_count']} columns) - {table_info['business_domain']}")
        
        # Show business terminology
        print(f"\n🎯 Business terminology loaded:")
        print(f"  - Member terms: {len(repository['business_terminology']['member_terms'])}")
        print(f"  - Fund terms: {len(repository['business_terminology']['fund_terms'])}")
        print(f"  - System terms: {len(repository['business_terminology']['system_terms'])}")
        
        print(f"\n🚀 Next steps:")
        print(f"  1. Load this repository into your AI agent")
        print(f"  2. Use business terminology for better query understanding")
        print(f"  3. Apply validation rules to generated queries")
        print(f"  4. Use query templates for common patterns")
        
    except Exception as e:
        print(f"❌ Error creating repository: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
