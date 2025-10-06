#!/usr/bin/env python3
"""
Create AI Schema Repository from Excel files
"""

import pandas as pd
import json
import os
from collections import defaultdict

def load_schema_data():
    """Load schema data from Excel files"""
    print("Loading schema data from Excel files...")
    
    # Load BISQL3_SF.xlsx
    sf_objects = pd.read_excel('BISQL3_SF.xlsx', sheet_name='Object')
    sf_columns = pd.read_excel('BISQL3_SF.xlsx', sheet_name='column')
    
    # Load BISQL3 DB Object List.xlsx
    db_objects = pd.read_excel('BISQL3 DB Object List.xlsx', sheet_name='Object')
    db_columns = pd.read_excel('BISQL3 DB Object List.xlsx', sheet_name='Columns')
    db_procedures = pd.read_excel('BISQL3 DB Object List.xlsx', sheet_name='Sheet3')
    
    print(f"Loaded {len(sf_objects)} objects from BISQL3_SF")
    print(f"Loaded {len(sf_columns)} columns from BISQL3_SF")
    print(f"Loaded {len(db_objects)} objects from BISQL3 DB Object List")
    print(f"Loaded {len(db_columns)} columns from BISQL3 DB Object List")
    print(f"Loaded {len(db_procedures)} procedures from BISQL3 DB Object List")
    
    return {
        'sf_objects': sf_objects,
        'sf_columns': sf_columns,
        'db_objects': db_objects,
        'db_columns': db_columns,
        'db_procedures': db_procedures
    }

def create_table_repository(data):
    """Create a comprehensive table repository"""
    print("\nCreating table repository...")
    
    # Combine all objects
    all_objects = pd.concat([
        data['sf_objects'],
        data['db_objects']
    ], ignore_index=True)
    
    # Combine all columns
    all_columns = pd.concat([
        data['sf_columns'],
        data['db_columns']
    ], ignore_index=True)
    
    # Create table repository
    table_repo = {}
    
    for _, obj in all_objects.iterrows():
        schema_name = obj['schema_name']
        object_name = obj['object_name']
        object_type = obj['object_type']
        
        # Get columns for this object
        obj_columns = all_columns[
            (all_columns['schema_name'] == schema_name) & 
            (all_columns['object_name'] == object_name)
        ]
        
        # Create table entry
        table_key = f"{schema_name}.{object_name}"
        table_repo[table_key] = {
            'schema': schema_name,
            'table_name': object_name,
            'object_type': object_type,
            'columns': [],
            'column_count': len(obj_columns),
            'business_context': infer_business_context(object_name, obj_columns)
        }
        
        # Add column details
        for _, col in obj_columns.iterrows():
            column_info = {
                'name': col['column_name'],
                'ordinal': col['ordinal'],
                'data_type': col['data_type'],
                'is_nullable': bool(col['is_nullable']),
                'business_meaning': infer_column_meaning(col['column_name'], object_name)
            }
            table_repo[table_key]['columns'].append(column_info)
    
    return table_repo

def infer_business_context(table_name, columns):
    """Infer business context from table name and columns"""
    context = {
        'domain': 'unknown',
        'purpose': 'unknown',
        'key_entities': [],
        'common_queries': []
    }
    
    table_lower = table_name.lower()
    
    # Domain detection
    if any(keyword in table_lower for keyword in ['member', 'user', 'person', 'identity']):
        context['domain'] = 'member_management'
    elif any(keyword in table_lower for keyword in ['investment', 'fund', 'product', 'price']):
        context['domain'] = 'investment_management'
    elif any(keyword in table_lower for keyword in ['task', 'workflow', 'process']):
        context['domain'] = 'workflow_management'
    elif any(keyword in table_lower for keyword in ['admin', 'system', 'config']):
        context['domain'] = 'system_administration'
    elif any(keyword in table_lower for keyword in ['report', 'analytics', 'dashboard']):
        context['domain'] = 'reporting_analytics'
    
    # Purpose detection
    if any(keyword in table_lower for keyword in ['staging', 'temp', 'import']):
        context['purpose'] = 'data_staging'
    elif any(keyword in table_lower for keyword in ['log', 'audit', 'history']):
        context['purpose'] = 'audit_logging'
    elif any(keyword in table_lower for keyword in ['lookup', 'reference', 'master']):
        context['purpose'] = 'reference_data'
    elif any(keyword in table_lower for keyword in ['transaction', 'event', 'activity']):
        context['purpose'] = 'transaction_data'
    
    # Key entities detection
    if hasattr(columns, 'iterrows'):
        column_names = [col['column_name'].lower() for _, col in columns.iterrows()]
    else:
        column_names = [col['column_name'].lower() for col in columns]
    
    if any('member' in col for col in column_names):
        context['key_entities'].append('member')
    if any('fund' in col for col in column_names):
        context['key_entities'].append('fund')
    if any('investment' in col for col in column_names):
        context['key_entities'].append('investment')
    if any('date' in col for col in column_names):
        context['key_entities'].append('temporal_data')
    
    # Common queries
    if context['domain'] == 'member_management':
        context['common_queries'] = [
            "Find members by criteria",
            "Get member contact information",
            "List members by fund",
            "Get member demographics"
        ]
    elif context['domain'] == 'investment_management':
        context['common_queries'] = [
            "Get investment performance",
            "List fund products",
            "Get price history",
            "Calculate returns"
        ]
    
    return context

def infer_column_meaning(column_name, table_name):
    """Infer business meaning of a column"""
    col_lower = column_name.lower()
    table_lower = table_name.lower()
    
    meanings = []
    
    # Common patterns
    if 'id' in col_lower and col_lower.endswith('id'):
        meanings.append('unique_identifier')
    elif 'name' in col_lower:
        meanings.append('descriptive_name')
    elif 'date' in col_lower:
        meanings.append('temporal_value')
    elif 'email' in col_lower:
        meanings.append('contact_information')
    elif 'phone' in col_lower:
        meanings.append('contact_information')
    elif 'address' in col_lower:
        meanings.append('location_information')
    elif 'balance' in col_lower:
        meanings.append('financial_value')
    elif 'amount' in col_lower:
        meanings.append('financial_value')
    elif 'status' in col_lower:
        meanings.append('state_indicator')
    elif 'flag' in col_lower:
        meanings.append('boolean_indicator')
    elif 'count' in col_lower:
        meanings.append('numeric_count')
    elif 'rate' in col_lower:
        meanings.append('percentage_value')
    
    # Table-specific meanings
    if 'member' in table_lower:
        if 'number' in col_lower:
            meanings.append('member_identifier')
        elif 'fund' in col_lower:
            meanings.append('fund_association')
    
    return meanings if meanings else ['unknown']

def create_business_terminology_mapping(data):
    """Create business terminology mapping"""
    print("\nCreating business terminology mapping...")
    
    terminology = {
        'business_terms': {},
        'technical_mappings': {},
        'query_patterns': {},
        'domain_specific_terms': {}
    }
    
    # Common business terms
    business_terms = {
        'member': ['member_number', 'member_id', 'member_no', 'identity_id'],
        'fund': ['fund_id', 'fund_product_id', 'sub_fund', 'fund_code'],
        'investment': ['investment_id', 'product_id', 'investment_option'],
        'balance': ['balance', 'amount', 'value', 'total'],
        'contact': ['email', 'phone', 'address', 'contact_info'],
        'demographics': ['age', 'gender', 'dob', 'date_of_birth'],
        'status': ['status', 'state', 'active', 'inactive'],
        'date': ['date', 'created', 'modified', 'effective', 'expiry']
    }
    
    terminology['business_terms'] = business_terms
    
    # Technical mappings
    technical_mappings = {
        'member_queries': {
            'find_member': "SELECT * FROM {table} WHERE member_number = ?",
            'member_contact': "SELECT member_number, email, phone FROM {table} WHERE member_number = ?",
            'member_by_fund': "SELECT * FROM {table} WHERE fund_id = ?",
            'member_demographics': "SELECT member_number, age, gender, dob FROM {table} WHERE member_number = ?"
        },
        'fund_queries': {
            'fund_products': "SELECT * FROM {table} WHERE fund_type = ?",
            'fund_performance': "SELECT * FROM {table} WHERE fund_id = ? AND date >= ?",
            'fund_members': "SELECT COUNT(*) FROM {table} WHERE fund_id = ?"
        }
    }
    
    terminology['technical_mappings'] = technical_mappings
    
    return terminology

def create_ai_repository():
    """Create the complete AI repository"""
    print("Creating AI Schema Repository...")
    print("=" * 50)
    
    # Load data
    data = load_schema_data()
    
    # Create table repository
    table_repo = create_table_repository(data)
    
    # Create business terminology
    terminology = create_business_terminology_mapping(data)
    
    # Create the complete repository
    ai_repository = {
        'metadata': {
            'created_at': pd.Timestamp.now().isoformat(),
            'total_tables': len(table_repo),
            'total_columns': sum(len(table['columns']) for table in table_repo.values()),
            'schemas': list(set(table['schema'] for table in table_repo.values())),
            'domains': list(set(table['business_context']['domain'] for table in table_repo.values()))
        },
        'tables': table_repo,
        'business_terminology': terminology,
        'query_templates': create_query_templates(table_repo),
        'validation_rules': create_validation_rules(table_repo)
    }
    
    return ai_repository

def create_query_templates(table_repo):
    """Create common query templates"""
    templates = {
        'member_queries': {
            'find_member_by_number': "SELECT * FROM {schema}.{table} WHERE member_number = ?",
            'find_member_by_email': "SELECT * FROM {schema}.{table} WHERE email = ?",
            'list_members_by_fund': "SELECT * FROM {schema}.{table} WHERE fund_id = ?",
            'member_demographics': "SELECT member_number, first_name, last_name, age, gender FROM {schema}.{table} WHERE member_number = ?"
        },
        'fund_queries': {
            'fund_products': "SELECT * FROM {schema}.{table} WHERE fund_type = ?",
            'fund_performance': "SELECT * FROM {schema}.{table} WHERE fund_id = ? AND date >= ?",
            'fund_members_count': "SELECT COUNT(*) as member_count FROM {schema}.{table} WHERE fund_id = ?"
        },
        'reporting_queries': {
            'summary_by_domain': "SELECT {domain_field}, COUNT(*) as count FROM {schema}.{table} GROUP BY {domain_field}",
            'date_range_query': "SELECT * FROM {schema}.{table} WHERE {date_field} BETWEEN ? AND ?",
            'top_records': "SELECT TOP {limit} * FROM {schema}.{table} ORDER BY {order_field} DESC"
        }
    }
    
    return templates

def create_validation_rules(table_repo):
    """Create validation rules for AI queries"""
    rules = {
        'required_filters': {
            'member_tables': ['deceased = N', 'active = 1'],
            'fund_tables': ['effective_date <= GETDATE()'],
            'investment_tables': ['status = active']
        },
        'data_type_validation': {
            'member_number': 'varchar/nvarchar',
            'email': 'varchar/nvarchar with @ symbol',
            'date_fields': 'datetime/datetime2',
            'amounts': 'decimal/float'
        },
        'business_rules': {
            'member_queries': 'Always filter out deceased members',
            'financial_queries': 'Include effective date filters',
            'contact_queries': 'Validate email format'
        }
    }
    
    return rules

def main():
    """Main function"""
    try:
        # Create AI repository
        ai_repo = create_ai_repository()
        
        # Save to JSON
        with open('ai_schema_repository.json', 'w', encoding='utf-8') as f:
            json.dump(ai_repo, f, indent=2, default=str)
        
        print(f"\n✅ AI Schema Repository created successfully!")
        print(f"📁 Saved to: ai_schema_repository.json")
        print(f"📊 Contains {ai_repo['metadata']['total_tables']} tables")
        print(f"📊 Contains {ai_repo['metadata']['total_columns']} columns")
        print(f"📊 Covers {len(ai_repo['metadata']['domains'])} business domains")
        
        # Show sample data
        print(f"\n📋 Sample tables:")
        for i, (table_key, table_info) in enumerate(list(ai_repo['tables'].items())[:5]):
            print(f"  {i+1}. {table_key} ({table_info['column_count']} columns) - {table_info['business_context']['domain']}")
        
        print(f"\n🎯 Next steps:")
        print(f"  1. Load this repository into your AI agent")
        print(f"  2. Use the business terminology for better query understanding")
        print(f"  3. Apply validation rules to generated queries")
        print(f"  4. Use query templates for common patterns")
        
    except Exception as e:
        print(f"❌ Error creating repository: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
