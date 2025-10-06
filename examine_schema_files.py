#!/usr/bin/env python3
"""
Examine Excel files containing database schemas
"""

import pandas as pd
import os
import json

def examine_excel_file(file_path):
    """Examine an Excel file and return its structure"""
    print(f"\n{'='*60}")
    print(f"Examining: {file_path}")
    print(f"{'='*60}")
    
    try:
        # Read all sheets
        excel_file = pd.ExcelFile(file_path)
        print(f"Number of sheets: {len(excel_file.sheet_names)}")
        print(f"Sheet names: {excel_file.sheet_names}")
        
        all_data = {}
        
        for sheet_name in excel_file.sheet_names:
            print(f"\n--- Sheet: {sheet_name} ---")
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            print(f"Shape: {df.shape} (rows x columns)")
            print(f"Columns: {list(df.columns)}")
            
            # Show first few rows
            print("\nFirst 3 rows:")
            print(df.head(3).to_string())
            
            # Check for data types
            print(f"\nData types:")
            print(df.dtypes)
            
            # Store data for analysis
            all_data[sheet_name] = {
                'columns': list(df.columns),
                'shape': df.shape,
                'sample_data': df.head(5).to_dict('records'),
                'dtypes': df.dtypes.to_dict()
            }
        
        return all_data
        
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None

def analyze_schema_structure(data):
    """Analyze the schema structure for AI understanding"""
    print(f"\n{'='*60}")
    print("SCHEMA ANALYSIS FOR AI")
    print(f"{'='*60}")
    
    # Look for common database schema patterns
    table_info = {}
    column_info = {}
    relationship_info = {}
    
    for sheet_name, sheet_data in data.items():
        print(f"\nAnalyzing sheet: {sheet_name}")
        
        columns = sheet_data['columns']
        sample_data = sheet_data['sample_data']
        
        # Look for table-related columns
        table_columns = []
        column_columns = []
        
        for col in columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['table', 'entity', 'object']):
                table_columns.append(col)
            elif any(keyword in col_lower for keyword in ['column', 'field', 'attribute', 'property']):
                column_columns.append(col)
        
        print(f"  Potential table columns: {table_columns}")
        print(f"  Potential column columns: {column_columns}")
        
        # Analyze sample data for patterns
        if sample_data:
            print(f"  Sample data patterns:")
            for i, row in enumerate(sample_data[:3]):
                print(f"    Row {i+1}: {row}")
    
    return {
        'table_info': table_info,
        'column_info': column_info,
        'relationship_info': relationship_info
    }

def create_ai_schema_repository(data):
    """Create a structured repository for AI understanding"""
    print(f"\n{'='*60}")
    print("CREATING AI SCHEMA REPOSITORY")
    print(f"{'='*60}")
    
    repository = {
        'database_schema': {},
        'business_terminology': {},
        'table_relationships': {},
        'common_queries': {},
        'field_descriptions': {}
    }
    
    # Process each sheet
    for sheet_name, sheet_data in data.items():
        print(f"\nProcessing sheet: {sheet_name}")
        
        columns = sheet_data['columns']
        sample_data = sheet_data['sample_data']
        
        # Try to identify table definitions
        if any('table' in col.lower() for col in columns):
            print("  -> Appears to be table definitions")
            repository['database_schema'][sheet_name] = {
                'type': 'table_definitions',
                'columns': columns,
                'sample_data': sample_data
            }
        
        # Try to identify column definitions
        elif any('column' in col.lower() for col in columns):
            print("  -> Appears to be column definitions")
            repository['database_schema'][sheet_name] = {
                'type': 'column_definitions',
                'columns': columns,
                'sample_data': sample_data
            }
        
        # Try to identify relationships
        elif any('relationship' in col.lower() or 'foreign' in col.lower() for col in columns):
            print("  -> Appears to be relationship definitions")
            repository['table_relationships'][sheet_name] = {
                'columns': columns,
                'sample_data': sample_data
            }
        
        else:
            print("  -> General schema information")
            repository['database_schema'][sheet_name] = {
                'type': 'general',
                'columns': columns,
                'sample_data': sample_data
            }
    
    return repository

def main():
    """Main function to examine schema files"""
    print("DATABASE SCHEMA FILE EXAMINER")
    print("=" * 60)
    
    # Files to examine
    files_to_examine = [
        'BISQL3_SF.xlsx',
        'BISQL3 DB Object List.xlsx'
    ]
    
    all_data = {}
    
    # Examine each file
    for file_path in files_to_examine:
        if os.path.exists(file_path):
            data = examine_excel_file(file_path)
            if data:
                all_data[file_path] = data
        else:
            print(f"File not found: {file_path}")
    
    # Analyze the data
    if all_data:
        print(f"\n{'='*60}")
        print("COMBINED ANALYSIS")
        print(f"{'='*60}")
        
        # Create AI repository
        ai_repository = create_ai_schema_repository(all_data)
        
        # Save repository to JSON
        with open('ai_schema_repository.json', 'w', encoding='utf-8') as f:
            json.dump(ai_repository, f, indent=2, default=str)
        
        print(f"\n✅ AI Schema Repository saved to: ai_schema_repository.json")
        print(f"✅ Repository contains {len(ai_repository['database_schema'])} schema definitions")
        
        # Generate recommendations
        print(f"\n{'='*60}")
        print("RECOMMENDATIONS FOR AI AGENT")
        print(f"{'='*60}")
        
        print("1. Load the schema repository into your AI agent")
        print("2. Use table and column definitions to understand database structure")
        print("3. Map business terminology to technical field names")
        print("4. Create query templates based on common patterns")
        print("5. Add validation rules based on data types and constraints")
        
    else:
        print("No valid Excel files found to analyze")

if __name__ == "__main__":
    main()
