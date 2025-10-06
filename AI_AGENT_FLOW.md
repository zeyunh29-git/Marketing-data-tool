# AI Agent Feature Flow

## User Interaction Flow

```
1. User selects "Ad Hoc Email" or "Ad Hoc Post" category
   ↓
2. "Use AI" button appears in action buttons
   ↓
3. User clicks "Use AI" button
   ↓
4. AI Agent Dialog opens
   ↓
5. User enters natural language description
   ↓
6. User clicks "Generate SQL"
   ↓
7. Backend processes request and generates SQL
   ↓
8. Generated SQL is displayed in preview
   ↓
9. User reviews and clicks "Use This Query"
   ↓
10. SQL is populated in main editor
    ↓
11. User can edit SQL if needed
    ↓
12. User runs query and exports results
```

## Technical Flow

```
Frontend (React)
├── AIAgentDialog Component
│   ├── User Input Textarea
│   ├── Generate SQL Button
│   ├── SQL Preview Area
│   └── Use Query Button
│
Backend (FastAPI)
├── /reports/ai-generate-sql endpoint
│   ├── Get database schema
│   ├── Analyze user input
│   ├── Generate SQL query
│   └── Return result
│
Database (SQL Server)
├── MKT.marketing_member_details table
├── Schema information
└── Sample data for context
```

## SQL Generation Process

```
User Input: "Show me all members with email addresses"
    ↓
Keyword Analysis: "show" + "members" + "email"
    ↓
Schema Context: Available columns and sample data
    ↓
SQL Generation: SELECT member_number, first_name, last_name, email 
                FROM MKT.marketing_member_details 
                WHERE deceased = 'N' AND email IS NOT NULL
    ↓
Validation: Basic SQL syntax check
    ↓
Return to Frontend: Generated SQL + schema context
```

## Validation Flow

```
SQL Text Input
    ↓
Real-time Validation
    ├── Check for SELECT statement
    ├── Check for FROM clause
    ├── Check balanced parentheses
    └── Return validation status
    ↓
Visual Indicators
    ├── 🟡 Pending (spinning)
    ├── ✅ Valid (green checkmark)
    └── ❌ Invalid (red alert)
    ↓
Button States
    ├── Enable Run Query (valid SQL)
    └── Disable Run Query (invalid SQL)
```
