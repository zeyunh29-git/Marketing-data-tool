# AI Agent Feature for SQL Query Generation

## Overview

The AI Agent feature allows users to generate SQL queries using natural language input in the Ad Hoc report categories. This feature is designed to make it easier for non-technical users to create database queries without needing to know SQL syntax.

## Features

### 1. AI Agent Button
- **Location**: Appears only in "Ad Hoc Email" and "Ad Hoc Post" report categories
- **Functionality**: Opens a dialog for natural language SQL generation
- **UI**: Clean button with bot icon and "Use AI" label

### 2. AI Agent Dialog
- **User Input**: Large textarea for natural language descriptions
- **SQL Generation**: Real-time SQL query generation based on user input
- **Schema Context**: Shows available database fields and sample data
- **Preview**: Generated SQL is displayed in a formatted code block
- **Validation**: Basic SQL syntax validation before applying

### 3. SQL Query Verification
- **Real-time Validation**: SQL syntax is validated as the user types
- **Visual Indicators**: 
  - 🟡 Pending validation (spinning indicator)
  - ✅ Valid SQL (green checkmark)
  - ❌ Invalid SQL (red alert icon)
- **Error Messages**: Helpful error messages for syntax issues
- **Button States**: Run Query button is disabled for invalid SQL

### 4. Integration with Existing Workflow
- **Seamless Integration**: Generated SQL is automatically populated in the main SQL editor
- **Full Editing**: Users can modify the generated SQL as needed
- **Template Saving**: Generated queries can be saved as templates
- **Query Execution**: Standard query execution and export functionality

## Technical Implementation

### Backend (FastAPI)
- **Endpoint**: `POST /reports/ai-generate-sql`
- **Input**: User input text and category
- **Output**: Generated SQL query and schema context
- **Schema Analysis**: Automatically retrieves database schema information
- **Rule-based Generation**: Currently uses keyword-based SQL generation (extensible to LLM)

### Frontend (React)
- **Component**: `AIAgentDialog` in `frontend/src/components/ui/ai-agent-dialog.tsx`
- **Integration**: Added to `ReportsPage.tsx` for Ad Hoc categories
- **API Client**: Extended `api.ts` with `generateSQLWithAI` function
- **Validation**: Client-side SQL syntax validation

### Database Schema
The AI agent has access to the following database structure:
- **Main Table**: `MKT.marketing_member_details`
- **Available Fields**: All columns from the marketing member details table
- **Sample Data**: Recent sample records for context
- **Related Tables**: Access to other MKT schema tables

## Usage Instructions

### For End Users
1. Navigate to Reports page
2. Select "Ad Hoc Email" or "Ad Hoc Post" category
3. Click the "Use AI" button
4. Describe what data you want to retrieve in natural language
5. Click "Generate SQL" to create the query
6. Review the generated SQL in the preview
7. Click "Use This Query" to apply it to your report
8. Edit the SQL if needed using the main editor
9. Run the query and export results as usual

### Example Queries
- "Show me all members with email addresses"
- "Count members by age group"
- "List members from New South Wales"
- "Get members with high balance"
- "Show recent members who joined this year"

## Configuration

### Backend Dependencies
```txt
transformers==4.35.0
torch==2.1.0
requests==2.31.0
```

### Environment Setup
1. Install Python dependencies: `pip install -r requirements.txt`
2. Start the FastAPI backend: `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
3. Start the React frontend: `npm run dev`

## Testing

Run the test script to verify AI agent functionality:
```bash
python test_ai_agent.py
```

This will test various natural language inputs and verify SQL generation.

## Future Enhancements

### Planned Improvements
1. **Local LLM Integration**: Replace rule-based generation with actual local LLM
2. **Advanced Validation**: More sophisticated SQL syntax validation
3. **Query Suggestions**: Suggest improvements to generated queries
4. **History**: Save and reuse previous AI-generated queries
5. **Multi-table Support**: Generate queries across multiple tables
6. **Query Explanation**: Explain what the generated SQL does

### Extensibility
The current implementation is designed to be easily extensible:
- **LLM Integration**: Replace `generate_sql_from_input` function with LLM calls
- **Additional Categories**: Add AI agent to other report categories
- **Custom Validation**: Extend SQL validation rules
- **Schema Awareness**: Add more sophisticated schema understanding

## Security Considerations

- **Input Validation**: All user inputs are validated before processing
- **SQL Injection Prevention**: Generated SQL uses parameterized queries where possible
- **Access Control**: AI agent respects existing user permissions
- **Audit Trail**: All generated queries are logged for security review

## Troubleshooting

### Common Issues
1. **AI Agent Button Not Showing**: Ensure you're in "Ad Hoc Email" or "Ad Hoc Post" category
2. **SQL Generation Fails**: Check backend server is running and database is accessible
3. **Invalid SQL Generated**: Use the SQL editor to manually fix syntax issues
4. **Schema Context Missing**: Verify database connection and table permissions

### Debug Mode
Enable debug logging by setting environment variable:
```bash
export DEBUG_AI_AGENT=true
```

## Support

For technical support or feature requests, please refer to the main project documentation or contact the development team.
