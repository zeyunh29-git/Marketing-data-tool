# Mailchimp Service Troubleshooting Guide

## Overview
The Mailchimp service can work in two modes:
1. **Mock Mode**: Without database connection (uses mock data)
2. **Database Mode**: With database connection (loads real API credentials)

## Quick Test Commands

### 1. Test Mock Mode (No Database Required)
```bash
cd apps/py-exec
python simple_mailchimp_test.py
```

### 2. Test with Database Connection
```bash
cd apps/py-exec
python test_mailchimp_connection.py
```

### 3. Test API Endpoint
```bash
# First start the server
cd apps/py-exec
python -m uvicorn app.main:app --reload

# Then test the endpoint
curl http://localhost:8000/mailchimp/test-connection
```

## Common Issues and Solutions

### Issue 1: Database Connection Failed
**Symptoms**: Error when initializing with database connection
**Solution**: 
1. Check if SQL Server is running
2. Verify database connection string in `app/main.py`
3. Ensure the `MKT.mailchimp_info` table exists

### Issue 2: API Key Not Found
**Symptoms**: Service falls back to mock data
**Solution**:
1. Run the database setup script:
   ```bash
   python create_mailchimp_tables.py
   ```
2. Insert your real Mailchimp API key:
   ```sql
   UPDATE MKT.mailchimp_info 
   SET key_value = 'your-actual-mailchimp-api-key-here' 
   WHERE key_name = 'autoemail_api_key'
   ```

### Issue 3: API Connection Failed
**Symptoms**: `test_connection()` returns error status
**Solution**:
1. Verify your Mailchimp API key is correct
2. Check if the API key has the right permissions
3. Ensure your Mailchimp account is active

## Step-by-Step Setup

### 1. Database Setup
```bash
# Run the table creation script
cd apps/py-exec
python create_mailchimp_tables.py
```

### 2. Add Your Mailchimp API Key
You can do this via the API endpoint:
```bash
curl -X POST http://localhost:8000/mailchimp/secrets \
  -H "Content-Type: application/json" \
  -d '{
    "api_key": "your-mailchimp-api-key-here",
    "server_prefix": "us1"
  }'
```

Or directly in the database:
```sql
UPDATE MKT.mailchimp_info 
SET key_value = 'your-mailchimp-api-key-here' 
WHERE key_name = 'autoemail_api_key'
```

### 3. Test the Connection
```bash
# Test the service directly
python simple_mailchimp_test.py

# Test via API
curl http://localhost:8000/mailchimp/test-connection
```

## Expected Results

### Mock Mode (No Database)
- ✅ Service initializes successfully
- ✅ Uses mock API key: "mock-api-key"
- ✅ Returns mock audiences
- ✅ Connection test may fail (expected with mock key)

### Database Mode (With Real API Key)
- ✅ Service initializes successfully
- ✅ Loads real API key from database
- ✅ Returns real audiences from Mailchimp
- ✅ Connection test succeeds

## Debugging Tips

1. **Check the logs**: Look for error messages in the console output
2. **Verify database**: Ensure the `MKT.mailchimp_info` table exists and has data
3. **Test API key**: Try your Mailchimp API key in a tool like Postman
4. **Check permissions**: Ensure your API key has the right permissions in Mailchimp

## Files to Check

- `mailchimp_service.py` - Main service class
- `test_mailchimp_connection.py` - Comprehensive test script
- `simple_mailchimp_test.py` - Simple test script
- `app/main.py` - API endpoints and database connection
- `mailchimp_info_table.sql` - Database schema
- `create_mailchimp_tables.py` - Database setup script
