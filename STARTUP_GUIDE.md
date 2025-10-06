# Marketing Data Tools - Complete Startup Guide

## 🚀 Quick Start

### Option 1: Use the Startup Scripts (Recommended)
```bash
# Windows Batch
start_servers.bat

# Windows PowerShell
.\start_servers.ps1
```

### Option 2: Manual Startup

#### 1. Start Backend Server (FastAPI + SQL AI Agent)
```bash
cd apps/py-exec/app
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

#### 2. Start Frontend Server (React + Vite)
```bash
cd frontend
pnpm install  # (if not already done)
pnpm dev
```

## 🌐 Access Points

Once both servers are running:

- **Frontend (Main UI)**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **SQL AI Agent Test**: http://localhost:8000/reports/sql-ai-agent/test

## ✅ What's Working

### Backend (FastAPI + SQL AI Agent v2)
- ✅ SQL AI Agent v2 fully integrated
- ✅ Natural language to SQL conversion
- ✅ All existing endpoints working
- ✅ Database connectivity
- ✅ Excel file processing
- ✅ Report generation

### Frontend (React + Vite)
- ✅ Modern React application
- ✅ Dashboard with charts
- ✅ Event management
- ✅ Data execution
- ✅ Reports interface
- ✅ SQL AI Agent integration

## 🧪 Testing the System

### Test Backend API
```bash
# Health check
curl http://localhost:8000/health

# SQL AI Agent test
curl http://localhost:8000/reports/sql-ai-agent/test

# Generate SQL
curl -X POST "http://localhost:8000/reports/sql-ai-agent" \
  -H "Content-Type: application/json" \
  -d '{"user_input": "count active members by state", "execute_query": false}'
```

### Test Frontend
1. Open http://localhost:5173 in your browser
2. Navigate through the different sections
3. Try the SQL AI Agent features

## 🔧 Troubleshooting

### Backend Issues
- **Port 8000 in use**: Kill existing processes or use different port
- **Module not found**: Make sure you're in `apps/py-exec/app` directory
- **Database connection**: Check SQL Server connection string

### Frontend Issues
- **Port 5173 in use**: Vite will automatically use next available port
- **Dependencies**: Run `pnpm install` in frontend directory
- **Build errors**: Check for TypeScript/React errors

### SQL AI Agent Issues
- **Excel schema not found**: Check `BISQL3 DB Object List.xlsx` is in project root
- **Agent not initialized**: Check console logs for initialization errors

## 📋 Available Features

### SQL AI Agent v2
- Natural language to SQL conversion
- Business rule mapping (active members, exited, etc.)
- Age band analysis
- Date filtering (last N months/years)
- Aggregation functions (COUNT, SUM, AVG, etc.)
- Complex WHERE conditions
- Grouping and ordering

### Frontend Features
- Dashboard with analytics
- Event management
- Data execution
- Report generation
- SQL query interface
- Excel file processing

## 🎯 Next Steps

1. **Start both servers** using the scripts above
2. **Test the SQL AI Agent** through the frontend
3. **Explore the dashboard** and analytics
4. **Try generating SQL queries** with natural language
5. **Process Excel files** with member data

## 📞 Support

If you encounter issues:
1. Check the console logs for both servers
2. Verify all dependencies are installed
3. Ensure database connectivity
4. Check file paths and permissions

The system is fully integrated and ready for use! 🎉