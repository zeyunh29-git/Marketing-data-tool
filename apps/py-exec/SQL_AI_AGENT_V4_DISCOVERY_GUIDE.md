# SQL AI Agent v4 - Discovery Pattern Guide

## Overview

SQL AI Agent v4 introduces a **discovery pattern** that allows users to:
1. **Discover** the best matching tables from the Excel schema
2. **Review** suggested columns based on the query
3. **Confirm** their choice before SQL generation
4. **Generate** SQL with the confirmed table and columns

This provides better control and transparency in the SQL generation process.

## New Architecture

### Two-Phase Process

#### Phase 1: Discovery
```python
discovery = agent.discover("Show pension members' web login count", top_k=3)
# Returns:
# {
#   "candidates": [
#     {"table": "dbo.PensionMemberData", "score": 5, "matching_columns": [...]},
#     {"table": "dbo.MemberData", "score": 3, "matching_columns": [...]},
#     {"table": "dbo.EmployerData", "score": 1, "matching_columns": [...]}
#   ],
#   "suggested_projection": ["Sub Fund", "Member Number", "First Name", ...],
#   "ask_confirmation": True,
#   "message": "Found 3 candidate table(s). Please select a table and review the suggested columns."
# }
```

#### Phase 2: Generation
```python
sql, meta = agent.generate_sql(
    "Show pension members' web login count",
    forced_table="dbo.PensionMemberData",
    forced_columns=["Sub Fund", "Member Number", "First Name", "Last Name", "Web Login Count"]
)
```

## API Endpoints

### 1. Discovery Endpoint
**POST** `/reports/sql-ai-agent/discover`

**Request:**
```json
{
  "user_input": "Show pension members' web login count in last 12 months",
  "top_k": 3
}
```

**Response:**
```json
{
  "candidates": [
    {
      "table": "dbo.PensionMemberData",
      "schema": "dbo",
      "name": "PensionMemberData",
      "score": 5,
      "matching_columns": ["Web Login Count", "Last Web Login Date", "Account Type"],
      "total_columns": 25
    },
    {
      "table": "dbo.MemberData",
      "schema": "dbo", 
      "name": "MemberData",
      "score": 3,
      "matching_columns": ["Member Number", "Account Type"],
      "total_columns": 15
    }
  ],
  "suggested_projection": [
    "Sub Fund",
    "Member Number", 
    "First Name",
    "Last Name",
    "Web Login Count",
    "Last Web Login Date"
  ],
  "ask_confirmation": true,
  "message": "Found 2 candidate table(s). Please select a table and review the suggested columns."
}
```

### 2. Generation Endpoint
**POST** `/reports/sql-ai-agent/generate`

**Request:**
```json
{
  "user_input": "Show pension members' web login count in last 12 months",
  "table": "dbo.PensionMemberData",
  "columns": [
    "Sub Fund",
    "Member Number",
    "First Name", 
    "Last Name",
    "Web Login Count",
    "Last Web Login Date"
  ],
  "execute_query": false
}
```

**Response:**
```json
{
  "generated_sql": "SELECT [Sub Fund], [Member Number], [First Name], [Last Name], [Web Login Count], [Last Web Login Date] FROM [dbo].[PensionMemberData] WHERE [Account Type] = 'Income' AND [Last Web Login Date] >= DATEADD(month, -12, CAST(GETDATE() AS date)) ORDER BY [Last Web Login Date] DESC",
  "metadata": {
    "chosen_table": "dbo.PensionMemberData",
    "mentioned_columns": ["Sub Fund", "Member Number", "First Name", "Last Name", "Web Login Count", "Last Web Login Date"],
    "age_bands": [],
    "date_col": "Last Web Login Date",
    "date_predicate": "Last Web Login Date >= DATEADD(month, -12, CAST(GETDATE() AS date))",
    "group_by": [],
    "aggregates": [],
    "distinct": false,
    "top_n": null,
    "forced_table": "dbo.PensionMemberData",
    "forced_columns": ["Sub Fund", "Member Number", "First Name", "Last Name", "Web Login Count", "Last Web Login Date"]
  },
  "user_input": "Show pension members' web login count in last 12 months",
  "confirmed_table": "dbo.PensionMemberData",
  "confirmed_columns": ["Sub Fund", "Member Number", "First Name", "Last Name", "Web Login Count", "Last Web Login Date"],
  "executed": false,
  "execution_result": null
}
```

## Usage Examples

### Example 1: Basic Discovery and Generation

```bash
# Step 1: Discover tables
curl -X POST "http://localhost:8000/reports/sql-ai-agent/discover" \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Show pension members web login count", "top_k": 3}'

# Step 2: Generate SQL with confirmed table
curl -X POST "http://localhost:8000/reports/sql-ai-agent/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "Show pension members web login count",
    "table": "dbo.PensionMemberData",
    "columns": ["Sub Fund", "Member Number", "Web Login Count"],
    "execute_query": false
  }'
```

### Example 2: JavaScript/Frontend Integration

```javascript
// Step 1: Discovery
const discoveryResponse = await fetch('/reports/sql-ai-agent/discover', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_input: "Show pension members web login count",
    top_k: 3
  })
});

const discovery = await discoveryResponse.json();

// Step 2: User selects table and columns (in UI)
const selectedTable = discovery.candidates[0].table;
const selectedColumns = discovery.suggested_projection;

// Step 3: Generate SQL
const generateResponse = await fetch('/reports/sql-ai-agent/generate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_input: "Show pension members web login count",
    table: selectedTable,
    columns: selectedColumns,
    execute_query: false
  })
});

const result = await generateResponse.json();
console.log('Generated SQL:', result.generated_sql);
```

## Key Features

### 1. Smart Table Discovery
- **Scoring Algorithm**: Tables are scored based on column name matches with query terms
- **Multiple Candidates**: Returns top-k most relevant tables
- **Schema Information**: Includes schema, table name, and column counts

### 2. Intelligent Column Suggestions
- **Query Analysis**: Analyzes user query to suggest relevant columns
- **Business Logic**: Understands business terms like "pension members", "web login", etc.
- **Column Categories**: Suggests ID columns, name columns, and query-specific columns

### 3. Flexible SQL Generation
- **Forced Table**: Uses the user-confirmed table
- **Forced Columns**: Uses the user-confirmed column list
- **Business Rules**: Applies business logic and filters
- **Date Handling**: Supports relative dates (last 12 months, etc.)

### 4. Enhanced Metadata
- **Transparency**: Shows which table and columns were used
- **Traceability**: Tracks the decision-making process
- **Debugging**: Provides detailed information for troubleshooting

## Comparison with v2

| Feature | v2 (Direct) | v4 (Discovery) |
|---------|-------------|----------------|
| **Process** | Single-step | Two-step with confirmation |
| **Control** | Automatic table selection | User chooses table |
| **Transparency** | Limited | Full visibility |
| **Flexibility** | Fixed | User can modify columns |
| **Use Case** | Quick queries | Complex, important queries |

## Best Practices

### 1. When to Use Discovery Pattern
- **Complex Queries**: Multi-table scenarios
- **Important Reports**: Business-critical queries
- **Uncertain Schema**: When you're not sure which table to use
- **User Control**: When users want to review before generation

### 2. When to Use Direct Pattern (v2)
- **Simple Queries**: Single table, straightforward requests
- **Quick Prototyping**: Rapid iteration
- **Known Schema**: When you know the right table
- **Automated Processes**: When human confirmation isn't needed

### 3. Frontend Integration Tips
- **Show Candidates**: Display all candidate tables with scores
- **Column Editor**: Allow users to modify suggested columns
- **Preview SQL**: Show generated SQL before execution
- **Save Preferences**: Remember user's table/column preferences

## Testing

### Test Discovery Pattern
```bash
cd apps/py-exec
python test_sql_ai_agent_v4.py
```

### Test API Endpoints
```bash
cd apps/py-exec
python test_discovery_endpoints.py
```

### Test with Server Running
```bash
# Start server
cd apps/py-exec/app
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Test endpoints
curl -X POST "http://localhost:8000/reports/sql-ai-agent/discover" \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Show pension members web login count", "top_k": 3}'
```

## Migration from v2

The discovery pattern is **additive** - v2 endpoints still work:

- **v2 Endpoint**: `POST /reports/sql-ai-agent` (direct generation)
- **v4 Endpoints**: 
  - `POST /reports/sql-ai-agent/discover` (discovery)
  - `POST /reports/sql-ai-agent/generate` (confirmed generation)

You can use both patterns in the same application!

## Conclusion

SQL AI Agent v4 with discovery pattern provides:
- ✅ **Better Control**: Users choose tables and columns
- ✅ **More Transparency**: Full visibility into the process
- ✅ **Higher Accuracy**: User confirmation reduces errors
- ✅ **Flexibility**: Easy to modify and iterate
- ✅ **Backward Compatibility**: v2 still works

This makes it perfect for complex queries and business-critical reports where accuracy and control are important.

