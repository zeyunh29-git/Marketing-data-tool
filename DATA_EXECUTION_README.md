# Data Execution Feature

## Overview

The Data Execution feature allows users to execute marketing events with automatic data export functionality. It provides a user-friendly interface to select categories, events, and execution types, then automatically exports data to organized directories.

## Features

### 1. Category Selection
- Dropdown list populated from `marketing_event` table
- Shows all unique event categories
- Filters events based on selected category

### 2. Event Selection
- Shows only future events (start date >= today)
- Displays event name and start date
- Events are filtered by the selected category

### 3. Execution Options
Three types of execution are available:
- **Invite**: Calls `MKT.sp_process_marketing_event_invite` stored procedure
- **Reminder**: Calls `MKT.sp_process_marketing_event_reminder` stored procedure  
- **Simple Reminder**: Calls `MKT.sp_process_marketing_event_reminder_simple` stored procedure

### 4. Data Export
- Automatically exports all tables from `marketing_event_versions` for the selected event
- Creates separate files for admin and non-admin users:
  - **Admin users**: Email like 'admin@%' or 'security%'
  - **Non-admin users**: Email not like 'admin@%' and not like 'security%'
- Exports to `F:\reports\[category]\` directory
- Creates directory if it doesn't exist
- Files are named with timestamp: `[tablename]_[type]_[YYYYMMDD_HHMMSS].xlsx`

### 5. Results Display
- Shows execution status and run ID
- Displays counts for each exported table:
  - Admin user count
  - Non-admin user count
  - Total count
- Shows file paths for exported files

## API Endpoints

### Frontend API (`frontend/src/lib/api.ts`)

```typescript
// Get all categories
getCategories: () => http<Array<{event_category: string}>>(`/data-execution/categories`)

// Get events by category (future events only)
getEventsByCategory: (category: string) => http<EventSummary[]>(`/data-execution/events/${encodeURIComponent(category)}`)

// Execute data event
executeDataEvent: (eventId: string, kind: "invite" | "reminder" | "reminder_simple") => 
  http<any>(`/data-execution/execute`, { 
    method: "POST", 
    body: JSON.stringify({ event_id: eventId, kind }) 
  })
```

### Backend API (`apps/py-exec/app/main.py`)

#### GET `/data-execution/categories`
Returns all unique categories from marketing events.

#### GET `/data-execution/events/{category}`
Returns future events for a specific category.

#### POST `/data-execution/execute`
Executes a marketing event with data export.

**Request Body:**
```json
{
  "event_id": "string",
  "kind": "invite" | "reminder" | "reminder_simple"
}
```

**Response:**
```json
{
  "run_id": "string",
  "status": "Succeeded",
  "message": "string",
  "export_counts": {
    "admin_count": 5,
    "non_admin_count": 95,
    "total_count": 100
  },
  "file_paths": {
    "admin_file": "F:/reports/Newsletter/table1_admin_20240115_120000.xlsx",
    "non_admin_file": "F:/reports/Newsletter/table1_non_admin_20240115_120000.xlsx"
  }
}
```

## Database Tables Used

### Input Tables
- `MKT.Marketing_Event`: Source for categories and event details
- `MKT.Marketing_Event_Version`: Source for table names to export
- `MKT.marketing_event_run`: Tracks execution runs

### Output Tables
- Various tables referenced in `marketing_event_versions` (dynamically determined)

## File Structure

### Exported Files Location
```
F:\reports\
├── Newsletter\
│   ├── table1_admin_20240115_120000.xlsx
│   └── table1_non_admin_20240115_120000.xlsx
├── Campaign\
│   ├── table2_admin_20240115_120000.xlsx
│   └── table2_non_admin_20240115_120000.xlsx
└── Webinar\
    ├── table3_admin_20240115_120000.xlsx
    └── table3_non_admin_20240115_120000.xlsx
```

## Usage Instructions

1. **Navigate to Data Execution**: Click "Data Execution" in the sidebar
2. **Select Category**: Choose a category from the dropdown
3. **Select Event**: Choose a future event from the filtered list
4. **Choose Execution Type**: Click one of the three execution buttons:
   - **Invite**: For initial event invitations
   - **Reminder**: For follow-up reminders
   - **Simple Reminder**: For basic reminder notifications
5. **View Results**: Check the execution results and exported file counts

## Error Handling

- **Category Loading**: Displays error if categories cannot be loaded
- **Event Loading**: Shows error if events for selected category cannot be loaded
- **Execution**: Displays detailed error message if execution fails
- **Validation**: Prevents execution without selecting an event

## Testing

The feature includes comprehensive tests in `frontend/src/pages/DataExecutionPage.test.tsx` covering:
- Component rendering
- Category and event loading
- User interactions
- Execution flow
- Error scenarios
- Success scenarios

## Dependencies

### Frontend
- React with TypeScript
- React Router for navigation
- Tailwind CSS for styling

### Backend
- FastAPI
- pyodbc for database connectivity
- pandas for Excel export
- SQL Server database

## Security Considerations

- Admin/non-admin separation based on email patterns
- Input validation for event IDs and execution types
- Error handling to prevent information disclosure
- Database connection management with proper cleanup

## Future Enhancements

- Add execution history view
- Support for custom export formats
- Email notification on completion
- Batch execution for multiple events
- Export scheduling capabilities
