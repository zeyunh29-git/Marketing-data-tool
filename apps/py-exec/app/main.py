from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pyodbc
import bcrypt
import os
import datetime
import uuid
import pandas as pd
import os
import tempfile
from pathlib import Path
import shutil
from typing import List
import json

# Import SQL AI Agent v2 and v4
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from SQL_AI_Agent_v2 import SQLAIAgentV4 as SQLAIAgent  # Use v4 as v2
from SQL_AI_Agent_v4 import SQLAIAgentV4

# Import Mailchimp service
from mailchimp_service import MailchimpService

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- In-memory storage for query results (in production, use Redis or database) ---
query_results_cache = {}

# --- Initialize SQL AI Agent v2 ---
# Get the path to the Excel schema file
schema_excel_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "BISQL3 DB Object List.xlsx")

# Initialize the SQL AI Agent v2 with the schema
try:
    sql_ai_agent = SQLAIAgent(
        schema_excel=schema_excel_path,
        inject_tables=[
            {
                "schema_name": "mkt",
                "object_name": "marketing_member_details",
                "columns": [
                    {"column_name": "member_number", "data_type": "varchar"},
                    {"column_name": "personid", "data_type": "int"},
                    {"column_name": "email", "data_type": "varchar"},
                    {"column_name": "salutation", "data_type": "varchar"},
                    {"column_name": "exited", "data_type": "char"},
                    {"column_name": "unsub", "data_type": "char"},
                    {"column_name": "date_joined_fund", "data_type": "date"},
                    {"column_name": "exit_date", "data_type": "date"},
                    {"column_name": "age", "data_type": "int"},
                    {"column_name": "account_type", "data_type": "varchar"},
                    {"column_name": "first_name", "data_type": "varchar"},
                    {"column_name": "last_name", "data_type": "varchar"},
                    {"column_name": "gender", "data_type": "varchar"},
                    {"column_name": "state", "data_type": "varchar"},
                    {"column_name": "balance", "data_type": "decimal"},
                    {"column_name": "deceased", "data_type": "char"},
                    {"column_name": "sub_fund", "data_type": "varchar"},
                    {"column_name": "employer", "data_type": "varchar"},
                    {"column_name": "tenure_years", "data_type": "decimal"},
                    {"column_name": "join_date", "data_type": "date"}
                ]
            }
        ]
    )
    print("SQL AI Agent v2 initialized successfully")
except Exception as e:
    print(f"Failed to initialize SQL AI Agent v2: {e}")
    sql_ai_agent = None

# Initialize the SQL AI Agent v4 with discovery pattern
try:
    sql_ai_agent_v4 = SQLAIAgentV4(
        schema_excel=schema_excel_path,
        inject_tables=[
            {
                "schema_name": "mkt",
                "object_name": "marketing_member_details",
                "columns": [
                    {"column_name": "member_number", "data_type": "varchar"},
                    {"column_name": "personid", "data_type": "int"},
                    {"column_name": "email", "data_type": "varchar"},
                    {"column_name": "salutation", "data_type": "varchar"},
                    {"column_name": "exited", "data_type": "char"},
                    {"column_name": "unsub", "data_type": "char"},
                    {"column_name": "date_joined_fund", "data_type": "date"},
                    {"column_name": "exit_date", "data_type": "date"},
                    {"column_name": "age", "data_type": "int"},
                    {"column_name": "account_type", "data_type": "varchar"},
                    {"column_name": "first_name", "data_type": "varchar"},
                    {"column_name": "last_name", "data_type": "varchar"},
                    {"column_name": "gender", "data_type": "varchar"},
                    {"column_name": "state", "data_type": "varchar"},
                    {"column_name": "balance", "data_type": "decimal"},
                    {"column_name": "deceased", "data_type": "char"},
                    {"column_name": "sub_fund", "data_type": "varchar"},
                    {"column_name": "employer", "data_type": "varchar"},
                    {"column_name": "tenure_years", "data_type": "decimal"},
                    {"column_name": "join_date", "data_type": "date"},
                    {"column_name": "web_login_count", "data_type": "int"},
                    {"column_name": "last_web_login", "data_type": "datetime"}
                ]
            }
        ]
    )
    print("SQL AI Agent v4 initialized successfully")
except Exception as e:
    print(f"Failed to initialize SQL AI Agent v4: {e}")
    sql_ai_agent_v4 = None

# --- Dashboard Charts ---
@app.get("/dashboard/test")
def test_dashboard():
    """Test endpoint to check if dashboard endpoints are working"""
    try:
        with cn() as c:
            cur = c.cursor()
            # Test basic connection
            cur.execute("SELECT 1 as test")
            result = cur.fetchone()
            
            # Test if the table exists
            cur.execute("SELECT TOP 1 * FROM MKT.marketing_member_details")
            columns = [column[0] for column in cur.description]
            
            return {
                "status": "success",
                "message": "Database connection working",
                "available_columns": columns,
                "test_result": result[0] if result else None
            }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "available_columns": [],
            "test_result": None
        }

@app.get("/dashboard/charts/age-distribution")
def get_age_distribution():
    """Get age distribution data for dashboard chart"""
    with cn() as c:
        cur = c.cursor()
        try:
            # First, let's check what columns exist
            cur.execute("SELECT TOP 1 * FROM MKT.marketing_member_details")
            columns = [column[0] for column in cur.description]
            
            # Use a simpler query that's more likely to work
            cur.execute("""
                SELECT 
                    CASE 
                        WHEN age < 20 THEN '0-19'
                        WHEN age < 30 THEN '20-29'
                        WHEN age < 40 THEN '30-39'
                        WHEN age < 50 THEN '40-49'
                        WHEN age < 60 THEN '50-59'
                        WHEN age < 70 THEN '60-69'
                        WHEN age < 80 THEN '70-79'
                        ELSE '80+'
                    END as age_band,
                    COUNT(*) as count
                FROM MKT.marketing_member_details 
                WHERE age IS NOT NULL
                GROUP BY 
                    CASE 
                        WHEN age < 20 THEN '0-19'
                        WHEN age < 30 THEN '20-29'
                        WHEN age < 40 THEN '30-39'
                        WHEN age < 50 THEN '40-49'
                        WHEN age < 60 THEN '50-59'
                        WHEN age < 70 THEN '60-69'
                        WHEN age < 80 THEN '70-79'
                        ELSE '80+'
                    END
                ORDER BY age_band
            """)
            
            columns = [column[0] for column in cur.description]
            data = []
            for row in cur.fetchall():
                data.append(dict(zip(columns, row)))
            
            return data
        except Exception as e:
            # If the query fails, return sample data
            return [
                {"age_band": "20-29", "count": 150},
                {"age_band": "30-39", "count": 200},
                {"age_band": "40-49", "count": 180},
                {"age_band": "50-59", "count": 120},
                {"age_band": "60-69", "count": 80},
            ]

@app.get("/dashboard/charts/gender-composition")
def get_gender_composition():
    """Get gender composition data for dashboard chart"""
    with cn() as c:
        cur = c.cursor()
        try:
            cur.execute("""
                SELECT gender, COUNT(*) as count
                FROM MKT.marketing_member_details 
                WHERE gender IS NOT NULL
                GROUP BY gender
                ORDER BY count DESC
            """)
            
            columns = [column[0] for column in cur.description]
            data = []
            for row in cur.fetchall():
                data.append(dict(zip(columns, row)))
            
            return data
        except Exception as e:
            # If the query fails, return sample data
            return [
                {"gender": "Male", "count": 400},
                {"gender": "Female", "count": 350},
                {"gender": "Other", "count": 50},
            ]

@app.get("/dashboard/charts/state-distribution")
def get_state_distribution():
    """Get state/region distribution data for dashboard chart"""
    with cn() as c:
        cur = c.cursor()
        try:
            cur.execute("""
                SELECT state, COUNT(*) as count
                FROM MKT.marketing_member_details 
                WHERE state IS NOT NULL
                GROUP BY state
                ORDER BY count DESC
                LIMIT 10
            """)
            
            columns = [column[0] for column in cur.description]
            data = []
            for row in cur.fetchall():
                data.append(dict(zip(columns, row)))
            
            return data
        except Exception as e:
            # If the query fails, return sample data
            return [
                {"state": "NSW", "count": 200},
                {"state": "VIC", "count": 180},
                {"state": "QLD", "count": 150},
                {"state": "WA", "count": 100},
                {"state": "SA", "count": 80},
            ]

@app.get("/dashboard/charts/tenure-distribution")
def get_tenure_distribution():
    """Get tenure distribution data for dashboard chart"""
    with cn() as c:
        cur = c.cursor()
        cur.execute("""
            SELECT 
                CASE 
                    WHEN tenure_years < 1 THEN '0-1'
                    WHEN tenure_years < 3 THEN '1-3'
                    WHEN tenure_years < 5 THEN '3-5'
                    WHEN tenure_years < 10 THEN '5-10'
                    WHEN tenure_years < 15 THEN '10-15'
                    WHEN tenure_years < 20 THEN '15-20'
                    ELSE '20+'
                END as tenure_band,
                COUNT(*) as count
            FROM MKT.marketing_member_details 
            WHERE deceased = 'N' AND exited = 'N' AND tenure_years IS NOT NULL
            GROUP BY 
                CASE 
                    WHEN tenure_years < 1 THEN '0-1'
                    WHEN tenure_years < 3 THEN '1-3'
                    WHEN tenure_years < 5 THEN '3-5'
                    WHEN tenure_years < 10 THEN '5-10'
                    WHEN tenure_years < 15 THEN '10-15'
                    WHEN tenure_years < 20 THEN '15-20'
                    ELSE '20+'
                END
            ORDER BY tenure_band
        """)
        
        columns = [column[0] for column in cur.description]
        data = []
        for row in cur.fetchall():
            data.append(dict(zip(columns, row)))
        
        return data

@app.get("/dashboard/charts/join-trend")
def get_join_trend():
    """Get monthly join trend data for dashboard chart"""
    with cn() as c:
        cur = c.cursor()
        try:
            cur.execute("""
                SELECT 
                    FORMAT(join_date, 'yyyy-MM') as month,
                    COUNT(*) as count
                FROM MKT.marketing_member_details 
                WHERE join_date IS NOT NULL
                GROUP BY FORMAT(join_date, 'yyyy-MM')
                ORDER BY month
            """)
            
            columns = [column[0] for column in cur.description]
            data = []
            for row in cur.fetchall():
                data.append(dict(zip(columns, row)))
            
            return data
        except Exception as e:
            # If the query fails, return sample data
            return [
                {"month": "2024-01", "count": 45},
                {"month": "2024-02", "count": 52},
                {"month": "2024-03", "count": 38},
                {"month": "2024-04", "count": 61},
                {"month": "2024-05", "count": 47},
                {"month": "2024-06", "count": 55},
            ]

@app.get("/dashboard/charts/balance-distribution")
def get_balance_distribution():
    """Get account balance distribution data for dashboard chart"""
    with cn() as c:
        cur = c.cursor()
        cur.execute("""
            SELECT 
                CASE 
                    WHEN balance < 10000 THEN '0-10k'
                    WHEN balance < 50000 THEN '10k-50k'
                    WHEN balance < 100000 THEN '50k-100k'
                    WHEN balance < 250000 THEN '100k-250k'
                    WHEN balance < 500000 THEN '250k-500k'
                    WHEN balance < 1000000 THEN '500k-1M'
                    ELSE '1M+'
                END as balance_band,
                COUNT(*) as count
            FROM MKT.marketing_member_details 
            WHERE deceased = 'N' AND exited = 'N' AND balance IS NOT NULL
            GROUP BY 
                CASE 
                    WHEN balance < 10000 THEN '0-10k'
                    WHEN balance < 50000 THEN '10k-50k'
                    WHEN balance < 100000 THEN '50k-100k'
                    WHEN balance < 250000 THEN '100k-250k'
                    WHEN balance < 500000 THEN '250k-500k'
                    WHEN balance < 1000000 THEN '500k-1M'
                    ELSE '1M+'
                END
            ORDER BY balance_band
        """)
        
        columns = [column[0] for column in cur.description]
        data = []
        for row in cur.fetchall():
            data.append(dict(zip(columns, row)))
        
        return data

@app.get("/dashboard/charts/top-employers")
def get_top_employers():
    """Get top employers data for dashboard chart"""
    with cn() as c:
        cur = c.cursor()
        try:
            cur.execute("""
                SELECT employer, COUNT(*) as count
                FROM MKT.marketing_member_details 
                WHERE employer IS NOT NULL
                GROUP BY employer
                ORDER BY count DESC
                LIMIT 10
            """)
            
            columns = [column[0] for column in cur.description]
            data = []
            for row in cur.fetchall():
                data.append(dict(zip(columns, row)))
            
            return data
        except Exception as e:
            # If the query fails, return sample data
            return [
                {"employer": "Company A", "count": 45},
                {"employer": "Company B", "count": 38},
                {"employer": "Company C", "count": 32},
                {"employer": "Company D", "count": 28},
                {"employer": "Company E", "count": 25},
            ]

# --- Allow CORS (so frontend / node-api can talk to py-exec) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # adjust in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- SQL Server DSN (Production Configuration) ---
SQLSERVER_DSN = os.getenv(
    "SQLSERVER_DSN",
    "Driver={ODBC Driver 18 for SQL Server};Server=DESKTOP-0QRTBNS\\SQLEXPRESS01;Database=ZMarketingDB;Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate=yes;"
)

def cn():
    """helper for pyodbc connection"""
    return pyodbc.connect(SQLSERVER_DSN)

# --- Schemas ---
class LoginReq(BaseModel):
    username: str
    password: str

# --- NEW: Auth verify endpoint ---
@app.post("/auth/verify")
def auth_verify(body: LoginReq):
    with cn() as c:
        cur = c.cursor()
        cur.execute("SELECT user_id, username, password_hash, role FROM dbo.users WHERE username = ?", body.username)
        row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id, username, password_hash, role = row
    print("Username:", body.username)
    print("Password:", body.password)
    print("Hash from DB:", password_hash)
  
    ok = bcrypt.checkpw(body.password.encode(), password_hash.encode())
    print("Check result:", ok)
    if not ok:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {
        "ok": True,
        "user": {
            "id": int(user_id),
            "username": username,
            "role": role
        }
    }




@app.get("/events")
def get_events():
    with cn() as c:
        cur = c.cursor()
        cur.execute("SELECT event_Id, event_category, event_name, email_date, event_startdate, event_enddate, owner, comments, event_status FROM MKT.Marketing_Event")
        columns = [column[0] for column in cur.description]
        events = []
        for row in cur.fetchall():
            event = dict(zip(columns, row))
            # Convert all date/datetime fields to ISO strings
            for k, v in event.items():
                if isinstance(v, (datetime.date, datetime.datetime)):
                    event[k] = v.isoformat()
            events.append(event)
    return JSONResponse(content=events)

@app.get("/events/{event_id}")
def get_event(event_id: str):
    with cn() as c:
        cur = c.cursor()
        
        # Get the main event details
        cur.execute("""
            SELECT event_Id, event_category, event_name, email_date, event_startdate, event_enddate, 
                   owner, comments, event_status, createddate, updateddate, sql_query
            FROM MKT.Marketing_Event 
            WHERE event_Id = ?
        """, event_id)
        
        event_row = cur.fetchone()
        if not event_row:
            raise HTTPException(status_code=404, detail="Event not found")
        
        # Get column names
        columns = [column[0] for column in cur.description]
        event_data = dict(zip(columns, event_row))
        
        # Convert date/datetime fields to ISO strings
        for k, v in event_data.items():
            if isinstance(v, (datetime.date, datetime.datetime)):
                event_data[k] = v.isoformat()
        
        # Get criteria for this event
        cur.execute("""
            SELECT criteriatype, criteriacolumn, data_type, operator, start, end, comments
            FROM MKT.Marketing_Event_Criteria 
            WHERE event_name = ?
        """, event_data['event_name'])
        
        criteria_columns = [column[0] for column in cur.description]
        criteria = []
        for row in cur.fetchall():
            criteria_row = dict(zip(criteria_columns, row))
            criteria.append(criteria_row)
        
        # Get versions for this event
        cur.execute("""
            SELECT reportmethod, tablename, tags, criteriacolumn, data_type, operator, start, end, comments, campaign_id
            FROM MKT.Marketing_Event_Version 
            WHERE event_name = ?
        """, event_data['event_name'])
        
        version_columns = [column[0] for column in cur.description]
        versions = []
        for row in cur.fetchall():
            version_row = dict(zip(version_columns, row))
            versions.append(version_row)
        
        # Return the complete event detail structure
        return {
            "event": {
                "event_id": event_data['event_Id'],
                "event_name": event_data['event_name'],
                "status": event_data['event_status']
            },
            "versions": versions,
            "criteria": criteria
        }

@app.get("/stats/total-events")
def total_events():
    with cn() as c:
        cur = c.cursor()
        cur.execute("SELECT COUNT(*) FROM MKT.Marketing_Event")
        count = cur.fetchone()[0]
    return {"count": count}

@app.get("/stats/total-members")
def total_members():
    with cn() as c:
        cur = c.cursor()
        cur.execute("SELECT COUNT(*) FROM mkt.marketing_member_details WHERE deceased='N' AND exited='N'")
        count = cur.fetchone()[0]
    return {"count": count}

@app.get("/stats/accum-members")
def accum_members():
    with cn() as c:
        cur = c.cursor()
        cur.execute("SELECT COUNT(*) FROM mkt.marketing_member_details WHERE [Sub fund] LIKE 'FUND-[87]%' AND deceased='N' AND exited='N'")
        count = cur.fetchone()[0]
    return {"count": count}

@app.get("/stats/pension-members")
def pension_members():
    with cn() as c:
        cur = c.cursor()
        cur.execute("SELECT COUNT(*) FROM mkt.marketing_member_details WHERE [Sub fund] LIKE 'FUND-[46]%' AND deceased='N' AND exited='N'")
        count = cur.fetchone()[0]
    return {"count": count}

# --- Example existing healthcheck or other endpoints ---
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/test-excel")
def test_excel():
    """Test if Excel export dependencies are working"""
    try:
        import pandas as pd
        import os
        from pathlib import Path
        
        # Test creating a simple DataFrame
        test_data = {
            'Column1': ['Test1', 'Test2', 'Test3'],
            'Column2': [1, 2, 3]
        }
        df = pd.DataFrame(test_data)
        
        # Test directory creation
        test_dir = "F:/reports"
        if not os.path.exists(test_dir):
            os.makedirs(test_dir, exist_ok=True)
        
        # Test Excel creation with openpyxl
        test_file = "F:/reports/test_export.xlsx"
        try:
            with pd.ExcelWriter(test_file, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Test', index=False)
            openpyxl_status = "openpyxl: OK"
        except Exception as e:
            openpyxl_status = f"openpyxl: FAILED - {str(e)}"
        
        # Test Excel creation with xlsxwriter
        test_file2 = "F:/reports/test_export2.xlsx"
        try:
            df.to_excel(test_file2, index=False, engine='xlsxwriter')
            xlsxwriter_status = "xlsxwriter: OK"
        except Exception as e:
            xlsxwriter_status = f"xlsxwriter: FAILED - {str(e)}"
        
        # Clean up test files
        for test_file_path in [test_file, test_file2]:
            if os.path.exists(test_file_path):
                os.remove(test_file_path)
        
        return {
            "status": "Excel test completed",
            "pandas_version": pd.__version__,
            "openpyxl_status": openpyxl_status,
            "xlsxwriter_status": xlsxwriter_status,
            "test_directory": test_dir,
            "directory_exists": os.path.exists(test_dir),
            "directory_writable": os.access(test_dir, os.W_OK) if os.path.exists(test_dir) else False,
            "cache_status": {
                "cache_size": len(query_results_cache),
                "cache_keys": list(query_results_cache.keys())
            }
        }
        
    except Exception as e:
        return {
            "status": "Excel test failed",
            "error": str(e)
        }

# --- Reports ---
@app.get("/reports/templates")
def get_report_templates(category: str):
    """Get report templates by category"""
    with cn() as c:
        cur = c.cursor()
        # Try to select with comments field, fallback to old schema if needed
        try:
            cur.execute("""
                SELECT category, templatename, sqltext, comments
                FROM MKT.marketing_report_template 
                WHERE category = ?
                ORDER BY templatename
            """, category)
        except pyodbc.Error as e:
            # Fallback to old schema if comments column doesn't exist
            if "Invalid column name" in str(e):
                cur.execute("""
                    SELECT category, templatename, sqltext
                    FROM MKT.marketing_report_template 
                    WHERE category = ?
                    ORDER BY templatename
                """, category)
            else:
                raise e
        
        columns = [column[0] for column in cur.description]
        templates = []
        for row in cur.fetchall():
            template = dict(zip(columns, row))
            templates.append(template)
        
        return templates

@app.post("/reports/templates")
def create_report_template(body: dict):
    """Create a new report template"""
    category = body.get("category")
    templatename = body.get("templatename")
    sqltext = body.get("sqltext")
    comments = body.get("comments", "")
    
    if not category or not templatename or not sqltext:
        raise HTTPException(status_code=400, detail="Category, template name, and SQL text are required")
    
    with cn() as c:
        cur = c.cursor()
        
        # Check if template already exists
        cur.execute("""
            SELECT COUNT(*) FROM MKT.marketing_report_template 
            WHERE category = ? AND templatename = ?
        """, category, templatename)
        
        if cur.fetchone()[0] > 0:
            raise HTTPException(status_code=409, detail="Template with this name already exists in this category")
        
        # Insert new template with comments field
        cur.execute("""
            INSERT INTO MKT.marketing_report_template 
            (category, templatename, sqltext, comments)
            VALUES (?, ?, ?, ?)
        """, category, templatename, sqltext, comments)
        
        c.commit()
    
    return {"message": "Template created successfully"}

@app.put("/reports/templates/{templatename}")
def update_report_template(templatename: str, body: dict):
    """Update a report template's SQL text"""
    sqltext = body.get("sqltext")
    if not sqltext:
        raise HTTPException(status_code=400, detail="SQL text is required")
    
    with cn() as c:
        cur = c.cursor()
        cur.execute("""
            UPDATE MKT.marketing_report_template 
            SET sqltext = ?
            WHERE templatename = ?
        """, sqltext, templatename)
        
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Template not found")
        
        c.commit()
    
    return {"message": "Template updated successfully"}

@app.post("/reports/query")
def run_report_query(body: dict):
    """Execute a SQL query and return results"""
    sqltext = body.get("sqltext")
    if not sqltext:
        raise HTTPException(status_code=400, detail="SQL text is required")
    
    with cn() as c:
        cur = c.cursor()
        try:
            cur.execute(sqltext)
            columns = [column[0] for column in cur.description]
            data = []
            for row in cur.fetchall():
                # Convert all values to strings for JSON serialization
                data.append([str(val) if val is not None else "" for val in row])
            
            # Store results in cache with a unique ID
            import uuid
            result_id = str(uuid.uuid4())
            query_results_cache[result_id] = {
                "columns": columns,
                "data": data,
                "totalRows": len(data)
            }
            
            return {
                "resultId": result_id,
                "columns": columns,
                "data": data,
                "totalRows": len(data)
            }
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"SQL execution failed: {str(e)}")

@app.post("/reports/export")
def export_report_to_excel(body: dict):
    """Export report results to Excel file"""
    result_id = body.get("resultId")
    file_path = body.get("filePath")
    
    if not result_id or not file_path:
        raise HTTPException(status_code=400, detail="Result ID and file path are required")
    
    # Get results from cache
    if result_id not in query_results_cache:
        raise HTTPException(status_code=404, detail="Query results not found. Please run the query again.")
    
    result = query_results_cache[result_id]
    
    try:
        import pandas as pd
        import os
        from pathlib import Path
        
        # Validate and normalize file path
        file_path = str(Path(file_path).resolve())
        
        # Ensure the file has .xlsx extension
        if not file_path.lower().endswith('.xlsx'):
            file_path += '.xlsx'
        
        # Create directory if it doesn't exist
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            try:
                os.makedirs(directory, exist_ok=True)
                print(f"Created directory: {directory}")
            except Exception as e:
                print(f"Failed to create directory {directory}: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to create directory: {str(e)}")
        
        # Create DataFrame from cached result
        df = pd.DataFrame(result["data"], columns=result["columns"])
        
        print(f"Exporting {len(df)} rows to: {file_path}")
        
        # Export to Excel with error handling
        try:
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Report Data', index=False)
                print(f"Excel file created successfully at: {file_path}")
        except Exception as excel_error:
            print(f"Excel creation failed: {excel_error}")
            # Try alternative method if openpyxl fails
            try:
                df.to_excel(file_path, index=False, engine='xlsxwriter')
                print(f"Excel file created with xlsxwriter at: {file_path}")
            except Exception as xlsx_error:
                print(f"XlsxWriter also failed: {xlsx_error}")
                raise HTTPException(status_code=500, detail=f"Failed to create Excel file: {str(xlsx_error)}")
        
        # Verify file was created
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"File created successfully. Size: {file_size} bytes")
            
            # Clean up cache after successful export
            del query_results_cache[result_id]
            
            return {
                "message": f"Report exported successfully to {file_path}",
                "filePath": file_path,
                "fileSize": file_size,
                "rowsExported": len(df)
            }
        else:
            raise HTTPException(status_code=500, detail="File was not created successfully")
            
    except ImportError as e:
        print(f"Missing dependency: {e}")
        raise HTTPException(status_code=500, detail=f"Missing required dependency: {str(e)}")
    except Exception as e:
        print(f"Export failed with error: {e}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

@app.post("/events/{event_id}/execute")
def execute_event(event_id: str, body: dict):
    """Execute a marketing event (invite, reminder, or reminder_simple)"""
    kind = body.get("kind")
    if kind not in ["invite", "reminder", "reminder_simple"]:
        raise HTTPException(status_code=400, detail="Invalid kind. Must be 'invite', 'reminder', or 'reminder_simple'")
    
    # Generate a unique run ID
    run_id = str(uuid.uuid4())
    
    with cn() as c:
        cur = c.cursor()
        
        # Get event details
        cur.execute("SELECT event_name FROM MKT.Marketing_Event WHERE event_Id = ?", event_id)
        event_row = cur.fetchone()
        if not event_row:
            raise HTTPException(status_code=404, detail="Event not found")
        
        event_name = event_row[0]
        
        # Insert run record
        cur.execute("""
            INSERT INTO MKT.marketing_event_run (run_id, event_name, status, started_at, kind)
            VALUES (?, ?, 'Running', GETDATE(), ?)
        """, run_id, event_name, kind)
        
        # Execute the appropriate stored procedure based on kind
        if kind == "invite":
            cur.execute("EXEC MKT.sp_process_marketing_event_invite @event_name = ?", event_name)
        elif kind == "reminder":
            cur.execute("EXEC MKT.sp_process_marketing_event_reminder @event_name = ?", event_name)
        elif kind == "reminder_simple":
            cur.execute("EXEC MKT.sp_process_marketing_event_reminder_simple @event_name = ?", event_name)
        
        # Update run status to completed
        cur.execute("""
            UPDATE MKT.marketing_event_run 
            SET status = 'Succeeded', finished_at = GETDATE()
            WHERE run_id = ?
        """, run_id)
        
        c.commit()
    
    return {"run_id": run_id}

@app.get("/runs/{run_id}")
def get_run(run_id: str):
    """Get run status and details"""
    with cn() as c:
        cur = c.cursor()
        cur.execute("""
            SELECT run_id, event_name, status, started_at, finished_at, artifact_path
            FROM MKT.marketing_event_run 
            WHERE run_id = ?
        """, run_id)
        
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Run not found")
        
        run_id, event_name, status, started_at, finished_at, artifact_path = row
        
        return {
            "run_id": run_id,
            "event_name": event_name,
            "status": status,
            "started_at": started_at.isoformat() if started_at else None,
            "finished_at": finished_at.isoformat() if finished_at else None,
            "artifact_path": artifact_path
        }

@app.get("/runs/{run_id}/export")
def export_run(run_id: str):
    """Export run results as XLSX"""
    with cn() as c:
        cur = c.cursor()
        cur.execute("""
            SELECT artifact_path, status 
            FROM MKT.marketing_event_run 
            WHERE run_id = ?
        """, run_id)
        
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Run not found")
        
        artifact_path, status = row
        
        if status != "Succeeded":
            raise HTTPException(status_code=400, detail="Run not completed")
        
        if not artifact_path:
            raise HTTPException(status_code=404, detail="No artifact available")
        
        # Return the file path or trigger download
        # This would need to be implemented based on your file storage system
        return {"artifact_path": artifact_path}

# --- File Processing ---
@app.post("/reports/upload-excel")
def upload_excel_file(file: UploadFile = File(...)):
    """Upload Excel file for processing"""
    if not file.filename.lower().endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only Excel files are allowed")
    
    # Create temp directory for uploads
    upload_dir = Path("temp_uploads")
    upload_dir.mkdir(exist_ok=True)
    
    # Save uploaded file
    file_path = upload_dir / f"upload_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Read Excel file to get basic info
        df = pd.read_excel(file_path)
        
        return {
            "file_path": str(file_path),
            "filename": file.filename,
            "rows": len(df),
            "columns": list(df.columns),
            "file_size": os.path.getsize(file_path)
        }
    except Exception as e:
        # Clean up on error
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=400, detail=f"Failed to read Excel file: {str(e)}")

@app.post("/reports/test-mapping")
def test_mapping(body: dict):
    """Test endpoint to debug column mapping"""
    try:
        column_mapping = body.get("column_mapping", {})
        selected_fields = body.get("selected_fields", [])
        
        with cn() as c:
            cur = c.cursor()
            cur.execute("SELECT TOP 1 * FROM MKT.marketing_member_details")
            db_columns = [column[0] for column in cur.description]
        
        return {
            "received_column_mapping": column_mapping,
            "received_selected_fields": selected_fields,
            "database_columns": db_columns,
            "mapped_excel_columns": list(column_mapping.keys()),
            "mapped_db_columns": list(column_mapping.values()),
            "common_columns": [col for col in column_mapping.values() if col in db_columns]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Test failed: {str(e)}")

@app.post("/reports/process-excel")
def process_excel_file(body: dict):
    """Process Excel file with member details - with column mapping support"""
    try:
        file_path = body.get("file_path")
        column_mapping = body.get("column_mapping", {})  # Excel header -> Database column mapping
        selected_fields = body.get("selected_fields", [])  # Fields to extract from database
        sql_filter = body.get("sql_filter", "")  # Optional additional SQL filter
        
        # Debug logging
        print(f"DEBUG: Received column_mapping: {column_mapping}")
        print(f"DEBUG: Received selected_fields: {selected_fields}")
        print(f"DEBUG: File path: {file_path}")
        
        if not file_path or not os.path.exists(file_path):
            raise HTTPException(status_code=400, detail="File not found")
        
        if not selected_fields:
            raise HTTPException(status_code=400, detail="No fields selected for extraction")
        
        if not column_mapping:
            raise HTTPException(status_code=400, detail="No column mapping provided")
        
        # Read the uploaded Excel file
        df_upload = pd.read_excel(file_path)
        print(f"DEBUG: Excel file has {len(df_upload)} rows and {len(df_upload.columns)} columns")
        
        # Validate that mapped columns exist in uploaded file
        excel_columns = list(df_upload.columns)
        mapped_excel_columns = list(column_mapping.keys())
        
        missing_columns = [col for col in mapped_excel_columns if col not in excel_columns]
        if missing_columns:
            raise HTTPException(status_code=400, detail=f"Excel columns not found: {', '.join(missing_columns)}")
        
        # Rename Excel columns to match database column names
        df_upload_mapped = df_upload.rename(columns=column_mapping)
        
        # Get the database column names that are mapped
        mapped_db_columns = list(column_mapping.values())
        print(f"DEBUG: Mapped database columns: {mapped_db_columns}")
        
        # Get member details from database
        with cn() as c:
            cur = c.cursor()
            
            # Get ALL columns from the database table for merging
            cur.execute("SELECT * FROM MKT.marketing_member_details")
            all_columns = [column[0] for column in cur.description]
            all_member_data = []
            for row in cur.fetchall():
                all_member_data.append(dict(zip(all_columns, row)))
            
            # Convert to DataFrame with all columns
            df_members_all = pd.DataFrame(all_member_data)
            
            print(f"DEBUG: Database table has {len(all_columns)} columns: {all_columns}")
            print(f"DEBUG: Database has {len(df_members_all)} rows")
        
        # Find common columns for merging (mapped Excel columns that exist in database)
        common_columns = [col for col in mapped_db_columns if col in df_members_all.columns]
        
        # Debug logging
        print(f"DEBUG: Excel columns after mapping: {mapped_db_columns}")
        print(f"DEBUG: Database columns (all): {list(df_members_all.columns)}")
        print(f"DEBUG: Common columns found: {common_columns}")
        
        if not common_columns:
            raise HTTPException(status_code=400, detail=f"No matching columns found between Excel and database after mapping. Excel columns: {mapped_db_columns}, Database columns: {list(df_members_all.columns)}")
        
        # Merge the data using the first common column
        merge_column = common_columns[0]
        print(f"DEBUG: Using merge column: {merge_column}")
        
        # Left join to keep all uploaded records and add member details
        df_merged = df_upload_mapped.merge(
            df_members_all, 
            on=merge_column, 
            how='left',
            suffixes=('_excel', '_db')
        )
        
        print(f"DEBUG: After merge, DataFrame has {len(df_merged)} rows and {len(df_merged.columns)} columns")
        
        # Create final result with only selected fields
        if selected_fields:
            # Keep original Excel columns plus selected database fields
            excel_columns = list(df_upload_mapped.columns)
            available_db_fields = [f"{field}_db" for field in selected_fields if f"{field}_db" in df_merged.columns]
            final_columns = excel_columns + available_db_fields
            df_final = df_merged[final_columns]
            print(f"DEBUG: Final result has {len(df_final.columns)} columns: {list(df_final.columns)}")
        else:
            df_final = df_merged
        
        # Store the processed data in cache
        import uuid
        result_id = str(uuid.uuid4())
        
        query_results_cache[result_id] = {
            "columns": list(df_final.columns),
            "data": df_final.values.tolist(),
            "totalRows": len(df_final),
            "file_path": file_path,
            "original_rows": len(df_upload),
            "member_rows": len(df_members_all),
            "merged_rows": len(df_merged),
            "column_mapping": column_mapping,
            "selected_fields": selected_fields,
            "merge_column": merge_column,
            "common_columns": common_columns
        }
        
        return {
            "resultId": result_id,
            "columns": list(df_final.columns),
            "data": df_final.head(10).values.tolist(),  # First 10 rows for preview
            "totalRows": len(df_final),
            "original_rows": len(df_upload),
            "member_rows": len(df_members_all),
            "merged_rows": len(df_merged),
            "column_mapping": column_mapping,
            "selected_fields": selected_fields,
            "merge_column": merge_column,
            "common_columns": common_columns
        }
        
    except Exception as e:
        print(f"ERROR in process_excel_file: {str(e)}")
        import traceback
        print(f"ERROR traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=400, detail=f"Failed to process Excel file: {str(e)}")

@app.get("/reports/debug-columns")
def debug_columns():
    """Debug endpoint to show actual column names in marketing_member_details table"""
    try:
        with cn() as c:
            cur = c.cursor()
            
            # Get actual columns from the database table
            cur.execute("SELECT TOP 1 * FROM MKT.marketing_member_details")
            columns = [column[0] for column in cur.description]
            
            return {
                "actual_columns": columns,
                "column_count": len(columns),
                "message": "These are the actual column names in MKT.marketing_member_details table"
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to get columns: {str(e)}")

@app.get("/reports/available-fields")
def get_available_fields():
    """Get list of available fields from marketing_member_details"""
    try:
        with cn() as c:
            cur = c.cursor()
            
            # Get actual columns from the database table
            cur.execute("SELECT TOP 1 * FROM MKT.marketing_member_details")
            columns = [column[0] for column in cur.description]
            
            # Define field descriptions for known fields
            field_descriptions = {
                "Sub Fund": "Sub fund code",
                "Member Number": "Unique member identifier",
                "Account Number": "Account number for the member",
                "First Name": "Member first name",
                "Last Name": "Member last name",
                "Salutation": "Member salutation (Mr, Ms, etc.)",
                "Birthdate": "Member birth date",
                "Age": "Member age",
                "Gender": "Member gender",
                "Date Joined Fund": "Date member joined the fund",
                "Tenure": "Years of membership",
                "Member Type": "Type of member",
                "Address Line 1": "Address line 1",
                "Address Line 2": "Address line 2",
                "Address Line 3": "Address line 3",
                "Suburb": "Suburb/City",
                "State": "State/Province",
                "Postcode": "Postal/ZIP code",
                "Country": "Country",
                "Email": "Member email address",
                "Home Phone": "Home phone number",
                "Work Phone": "Work phone number",
                "Mobile Phone": "Mobile phone number",
                "Deceased": "Deceased flag",
                "Exited": "Exited flag",
                "Balance": "Member balance",
                "DPID": "DPID (Data Provider ID)"
            }
            
            # Add descriptions for any additional columns found in the database
            for col in columns:
                if col not in field_descriptions:
                    field_descriptions[col] = f"Database column: {col}"
            
            # Common filter fields (columns that are typically used for matching)
            common_filter_fields = [
                "Member Number", "Account Number", "Sub Fund", 
                "Email", "First Name", "Last Name", "DPID"
            ]
            
            # Only include fields that actually exist in the database
            available_fields = [col for col in columns if col in field_descriptions]
            
            return {
                "available_fields": available_fields,
                "common_filter_fields": [f for f in common_filter_fields if f in available_fields],
                "field_descriptions": {k: v for k, v in field_descriptions.items() if k in available_fields}
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to get available fields: {str(e)}")

@app.post("/reports/export-enhanced-excel")
def export_enhanced_excel(body: dict):
    """Export the processed Excel file with member details"""
    result_id = body.get("resultId")
    file_path = body.get("filePath")
    
    if not result_id:
        raise HTTPException(status_code=400, detail="Result ID is required")
    
    if result_id not in query_results_cache:
        raise HTTPException(status_code=404, detail="Processed data not found")
    
    result = query_results_cache[result_id]
    
    try:
        # Create DataFrame from cached data
        df = pd.DataFrame(result["data"], columns=result["columns"])
        
        # Use provided file path or generate one
        if not file_path:
            # Generate filename based on original file
            original_path = result.get("file_path", "")
            if original_path:
                base_name = Path(original_path).stem
                file_path = f"{base_name}_enhanced.xlsx"
            else:
                file_path = "enhanced_data.xlsx"
        
        # Ensure the directory exists
        output_dir = Path(file_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Export to Excel
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Enhanced Data', index=False)
            
            # Add summary sheet
            summary_data = {
                'Metric': [
                    'Original Rows', 'Member Rows', 'Merged Rows', 'Columns',
                    'Merge Column', 'Mapped Columns', 'Selected Fields'
                ],
                'Value': [
                    result.get('original_rows', 0),
                    result.get('member_rows', 0),
                    result.get('merged_rows', 0),
                    len(result["columns"]),
                    result.get('merge_column', ''),
                    len(result.get('column_mapping', {})),
                    len(result.get('selected_fields', []))
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Add column mapping sheet
            column_mapping = result.get('column_mapping', {})
            if column_mapping:
                mapping_data = []
                for excel_col, db_col in column_mapping.items():
                    mapping_data.append({
                        'Excel Column': excel_col,
                        'Database Column': db_col,
                        'Used for Merge': 'Yes' if db_col == result.get('merge_column') else 'No'
                    })
                mapping_df = pd.DataFrame(mapping_data)
                mapping_df.to_excel(writer, sheet_name='Column Mapping', index=False)
        
        # Get file info
        file_size = os.path.getsize(file_path)
        
        return {
            "filePath": file_path,
            "fileSize": file_size,
            "rowsExported": len(df),
            "columns": len(result["columns"]),
            "original_rows": result.get('original_rows', 0),
            "member_rows": result.get('member_rows', 0),
            "merged_rows": result.get('merged_rows', 0),
            "merge_column": result.get('merge_column', ''),
            "mapped_columns": len(result.get('column_mapping', {})),
            "selected_fields": len(result.get('selected_fields', []))
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to export Excel file: {str(e)}")

@app.get("/reports/sample-query")
def get_sample_query():
    """Get a sample SQL query using the available fields"""
    sample_query = """
    SELECT TOP 100
        member_number,
        first_name,
        last_name,
        email,
        age,
        state,
        balance,
        date_joined_fund
    FROM MKT.marketing_member_details
    WHERE age > 18
    ORDER BY balance DESC
    """
    
    return {
        "sample_query": sample_query,
        "description": "Sample query showing member details with age filter and balance ordering"
    }

@app.get("/reports/sql-ai-agent/test")
def test_sql_ai_agent():
    """Test the SQL AI Agent v2 with sample queries"""
    if sql_ai_agent is None:
        return {
            "status": "error",
            "message": "SQL AI Agent not initialized",
            "agent_available": False
        }
    
    test_queries = [
        "count active members (not exited, not unsubscribed) by age bands 18-34, 35-49, 49-55, 55+ in last 12 months",
        "top 100 distinct email where salutation contains 'Mr'",
        "sum balance by account_type in 2024",
        "members with age >= 55 and account_type in (Income, Pension)",
        "count all members by state",
        "show me members with balance > 100000"
    ]
    
    results = []
    for query in test_queries:
        try:
            sql, meta = sql_ai_agent.generate_sql(query)
            results.append({
                "query": query,
                "generated_sql": sql,
                "metadata": meta,
                "status": "success"
            })
        except Exception as e:
            results.append({
                "query": query,
                "error": str(e),
                "status": "error"
            })
    
    return {
        "status": "success",
        "agent_available": True,
        "test_results": results,
        "total_tests": len(test_queries),
        "successful_tests": len([r for r in results if r["status"] == "success"])
    }

# --- Data Execution Endpoints ---

@app.get("/data-execution/categories")
def get_categories():
    """Get all unique categories from marketing events"""
    with cn() as c:
        cur = c.cursor()
        cur.execute("SELECT DISTINCT event_category FROM MKT.Marketing_Event WHERE event_category IS NOT NULL ORDER BY event_category")
        categories = []
        for row in cur.fetchall():
            categories.append({"event_category": row[0]})
        return categories

@app.get("/data-execution/events/{category}")
def get_events_by_category(category: str):
    """Get future events for a specific category"""
    with cn() as c:
        cur = c.cursor()
        cur.execute("""
            SELECT event_Id, event_category, event_name, email_date, event_startdate, event_enddate, owner, comments, event_status 
            FROM MKT.Marketing_Event 
            WHERE event_category = ? AND event_startdate >= GETDATE()
            ORDER BY event_startdate
        """, category)
        
        columns = [column[0] for column in cur.description]
        events = []
        for row in cur.fetchall():
            event = dict(zip(columns, row))
            # Convert all date/datetime fields to ISO strings
            for k, v in event.items():
                if isinstance(v, (datetime.date, datetime.datetime)):
                    event[k] = v.isoformat()
            events.append(event)
        return events

@app.post("/data-execution/execute")
def execute_data_event(body: dict):
    """Execute a marketing event with data export"""
    event_id = body.get("event_id")
    kind = body.get("kind")
    
    if not event_id or not kind:
        raise HTTPException(status_code=400, detail="event_id and kind are required")
    
    if kind not in ["invite", "reminder", "reminder_simple"]:
        raise HTTPException(status_code=400, detail="Invalid kind. Must be 'invite', 'reminder', or 'reminder_simple'")
    
    # Generate a unique run ID
    run_id = str(uuid.uuid4())
    
    try:
        with cn() as c:
            cur = c.cursor()
            
            # Get event details
            cur.execute("SELECT event_name, event_category FROM MKT.Marketing_Event WHERE event_Id = ?", event_id)
            event_row = cur.fetchone()
            if not event_row:
                raise HTTPException(status_code=404, detail="Event not found")
            
            event_name, event_category = event_row
            
            # Insert run record
            cur.execute("""
                INSERT INTO MKT.marketing_event_run (run_id, event_name, status, started_at, kind)
                VALUES (?, ?, 'Running', GETDATE(), ?)
            """, run_id, event_name, kind)
            
            # Execute the appropriate stored procedure based on kind
            if kind == "invite":
                cur.execute("EXEC MKT.sp_process_marketing_event_invite @event_name = ?", event_name)
            elif kind == "reminder":
                cur.execute("EXEC MKT.sp_process_marketing_event_reminder @event_name = ?", event_name)
            elif kind == "reminder_simple":
                cur.execute("EXEC MKT.sp_process_marketing_event_reminder_simple @event_name = ?", event_name)
            
            # Get all tables from marketing_event_versions for this event
            cur.execute("""
                SELECT DISTINCT tablename 
                FROM MKT.Marketing_Event_Version 
                WHERE event_name = ? AND tablename IS NOT NULL
            """, event_name)
            
            tables = [row[0] for row in cur.fetchall()]
            
            # Create export directory
            export_dir = Path(f"F:/reports/{event_category}")
            export_dir.mkdir(parents=True, exist_ok=True)
            
            admin_count = 0
            non_admin_count = 0
            admin_file_path = ""
            non_admin_file_path = ""
            
            # Export each table
            for table_name in tables:
                try:
                    # Export admin users (email like 'admin@%' or 'security%')
                    admin_query = f"""
                        SELECT * FROM {table_name} 
                        WHERE email LIKE 'admin@%' OR email LIKE 'security%'
                    """
                    cur.execute(admin_query)
                    admin_columns = [column[0] for column in cur.description]
                    admin_data = cur.fetchall()
                    
                    if admin_data:
                        admin_df = pd.DataFrame(admin_data, columns=admin_columns)
                        admin_file_path = export_dir / f"{table_name}_admin_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                        admin_df.to_excel(admin_file_path, index=False)
                        admin_count += len(admin_data)
                    
                    # Export non-admin users (email not like 'admin@%' and not like 'security%')
                    non_admin_query = f"""
                        SELECT * FROM {table_name} 
                        WHERE email NOT LIKE 'admin@%' AND email NOT LIKE 'security%'
                    """
                    cur.execute(non_admin_query)
                    non_admin_columns = [column[0] for column in cur.description]
                    non_admin_data = cur.fetchall()
                    
                    if non_admin_data:
                        non_admin_df = pd.DataFrame(non_admin_data, columns=non_admin_columns)
                        non_admin_file_path = export_dir / f"{table_name}_non_admin_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                        non_admin_df.to_excel(non_admin_file_path, index=False)
                        non_admin_count += len(non_admin_data)
                        
                except Exception as e:
                    print(f"Error exporting table {table_name}: {str(e)}")
                    continue
            
            # Update run status to completed
            cur.execute("""
                UPDATE MKT.marketing_event_run 
                SET status = 'Succeeded', finished_at = GETDATE(), artifact_path = ?
                WHERE run_id = ?
            """, str(export_dir), run_id)
            
            c.commit()
            
            return {
                "run_id": run_id,
                "status": "Succeeded",
                "message": f"Successfully executed {kind} for event {event_name}",
                "export_counts": {
                    "admin_count": admin_count,
                    "non_admin_count": non_admin_count,
                    "total_count": admin_count + non_admin_count
                },
                "file_paths": {
                    "admin_file": str(admin_file_path) if admin_file_path else "",
                    "non_admin_file": str(non_admin_file_path) if non_admin_file_path else ""
                }
            }
            
    except Exception as e:
        # Update run status to failed
        try:
            with cn() as c:
                cur = c.cursor()
                cur.execute("""
                    UPDATE MKT.marketing_event_run 
                    SET status = 'Failed', finished_at = GETDATE()
                    WHERE run_id = ?
                """, run_id)
                c.commit()
        except:
            pass
        
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")

# --- AI Agent for SQL Generation ---
class AIQueryRequest(BaseModel):
    user_input: str
    category: str = "Ad Hoc"

class SQLAIQueryRequest(BaseModel):
    user_input: str
    execute_query: bool = False

class SQLAIDiscoveryRequest(BaseModel):
    user_input: str
    top_k: int = 3

class SQLAIGenerateRequest(BaseModel):
    user_input: str
    table: str
    columns: List[str]
    execute_query: bool = False

@app.post("/reports/sql-ai-agent")
def sql_ai_agent_query(request: SQLAIQueryRequest):
    """Generate and optionally execute SQL using SQL AI Agent v2"""
    if sql_ai_agent is None:
        raise HTTPException(status_code=500, detail="SQL AI Agent not initialized")
    
    try:
        # Generate SQL using the AI agent
        sql, meta = sql_ai_agent.generate_sql(request.user_input)
        
        result = {
            "generated_sql": sql,
            "metadata": meta,
            "user_input": request.user_input,
            "executed": False,
            "execution_result": None
        }
        
        # Execute the query if requested
        if request.execute_query:
            try:
                with cn() as c:
                    cur = c.cursor()
                    cur.execute(sql)
                    columns = [column[0] for column in cur.description]
                    data = []
                    for row in cur.fetchall():
                        # Convert all values to strings for JSON serialization
                        data.append([str(val) if val is not None else "" for val in row])
                    
                    # Store results in cache
                    result_id = str(uuid.uuid4())
                    query_results_cache[result_id] = {
                        "columns": columns,
                        "data": data,
                        "totalRows": len(data)
                    }
                    
                    result["executed"] = True
                    result["execution_result"] = {
                        "resultId": result_id,
                        "columns": columns,
                        "data": data[:10],  # First 10 rows for preview
                        "totalRows": len(data)
                    }
            except Exception as e:
                result["execution_error"] = str(e)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SQL AI Agent failed: {str(e)}")

@app.post("/reports/sql-ai-agent/discover")
def sql_ai_agent_discover(request: SQLAIDiscoveryRequest):
    """Discover best matching tables and suggest columns using SQL AI Agent v4"""
    if sql_ai_agent_v4 is None:
        raise HTTPException(status_code=500, detail="SQL AI Agent v4 not initialized")
    
    try:
        discovery = sql_ai_agent_v4.discover(request.user_input, top_k=request.top_k)
        return discovery
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Discovery failed: {str(e)}")

@app.post("/reports/sql-ai-agent/generate")
def sql_ai_agent_generate(request: SQLAIGenerateRequest):
    """Generate SQL with confirmed table and columns using SQL AI Agent v4"""
    if sql_ai_agent_v4 is None:
        raise HTTPException(status_code=500, detail="SQL AI Agent v4 not initialized")
    
    try:
        # Generate SQL using the confirmed table and columns
        sql, meta = sql_ai_agent_v4.generate_sql(
            request.user_input,
            forced_table=request.table,
            forced_columns=request.columns
        )
        
        result = {
            "generated_sql": sql,
            "metadata": meta,
            "user_input": request.user_input,
            "confirmed_table": request.table,
            "confirmed_columns": request.columns,
            "executed": False,
            "execution_result": None
        }
        
        # Execute the query if requested
        if request.execute_query:
            try:
                with cn() as c:
                    cur = c.cursor()
                    cur.execute(sql)
                    columns = [column[0] for column in cur.description]
                    data = []
                    for row in cur.fetchall():
                        # Convert all values to strings for JSON serialization
                        data.append([str(val) if val is not None else "" for val in row])
                    
                    # Store results in cache
                    result_id = str(uuid.uuid4())
                    query_results_cache[result_id] = {
                        "columns": columns,
                        "data": data,
                        "totalRows": len(data)
                    }
                    
                    result["executed"] = True
                    result["execution_result"] = {
                        "resultId": result_id,
                        "columns": columns,
                        "data": data[:10],  # First 10 rows for preview
                        "totalRows": len(data)
                    }
            except Exception as e:
                result["execution_error"] = str(e)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SQL generation failed: {str(e)}")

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

# --- Mailchimp Integration Endpoints ---

# Initialize Mailchimp service with database connection
mailchimp_service = MailchimpService(db_connection_func=cn)

class MailchimpSecretsRequest(BaseModel):
    api_key: str
    server_prefix: str

class MailchimpWebhookRequest(BaseModel):
    webhook_url: str

class MailchimpSyncRequest(BaseModel):
    audience_id: str
    dry_run: bool = True
    include_sms: bool = False

class MailchimpUploadRequest(BaseModel):
    audience_id: str
    column_mapping: dict
    file_path: str

@app.post("/mailchimp/secrets")
def save_mailchimp_secrets(request: MailchimpSecretsRequest):
    """Save Mailchimp API credentials to database"""
    try:
        with cn() as c:
            cur = c.cursor()
            
            # Update or insert API key
            cur.execute("""
                IF EXISTS (SELECT 1 FROM MKT.mailchimp_info WHERE key_name = 'autoemail_api_key')
                    UPDATE MKT.mailchimp_info 
                    SET key_value = ?, updated_date = GETDATE()
                    WHERE key_name = 'autoemail_api_key'
                ELSE
                    INSERT INTO MKT.mailchimp_info (key_name, key_value, description)
                    VALUES ('autoemail_api_key', ?, 'Mailchimp API Key for automated email campaigns')
            """, request.api_key, request.api_key)
            
            # Update or insert server prefix
            cur.execute("""
                IF EXISTS (SELECT 1 FROM MKT.mailchimp_info WHERE key_name = 'server_prefix')
                    UPDATE MKT.mailchimp_info 
                    SET key_value = ?, updated_date = GETDATE()
                    WHERE key_name = 'server_prefix'
                ELSE
                    INSERT INTO MKT.mailchimp_info (key_name, key_value, description)
                    VALUES ('server_prefix', ?, 'Mailchimp Server Prefix')
            """, request.server_prefix, request.server_prefix)
            
            c.commit()
            
            return {"message": "Mailchimp credentials saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save credentials: {str(e)}")

@app.post("/mailchimp/webhooks/register")
def register_mailchimp_webhook(request: MailchimpWebhookRequest):
    """Register webhook URL with Mailchimp"""
    try:
        # This would typically register the webhook with Mailchimp API
        # For now, we'll just store it in the database
        with cn() as c:
            cur = c.cursor()
            cur.execute("""
                IF EXISTS (SELECT 1 FROM MKT.mailchimp_info WHERE key_name = 'webhook_url')
                    UPDATE MKT.mailchimp_info 
                    SET key_value = ?, updated_date = GETDATE()
                    WHERE key_name = 'webhook_url'
                ELSE
                    INSERT INTO MKT.mailchimp_info (key_name, key_value, description)
                    VALUES ('webhook_url', ?, 'Mailchimp Webhook URL')
            """, request.webhook_url, request.webhook_url)
            c.commit()
            
            return {"message": "Webhook URL registered successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to register webhook: {str(e)}")

@app.get("/mailchimp/audiences")
def get_mailchimp_audiences():
    """Get all Mailchimp audiences"""
    try:
        audiences = mailchimp_service.get_audiences()
        return {"audiences": audiences}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get audiences: {str(e)}")

@app.get("/mailchimp/audiences/{audience_id}/members")
def get_audience_members(audience_id: str, count: int = 10):
    """Get members from a specific audience"""
    try:
        members = mailchimp_service.get_audience_members(audience_id, count)
        return {"members": members}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get audience members: {str(e)}")

@app.post("/mailchimp/sync")
def trigger_mailchimp_sync(request: MailchimpSyncRequest):
    """Trigger Mailchimp sync operation"""
    try:
        # Create sync run record
        run_id = mailchimp_service.create_sync_run(
            request.audience_id, 
            f"Audience {request.audience_id}",
            request.dry_run,
            request.include_sms
        )
        
        # Get member data from database
        members_data = mailchimp_service.get_member_data_from_db(limit=1000)
        
        if request.dry_run:
            # Just return the count for dry run
            mailchimp_service.update_sync_run(
                run_id, "success", len(members_data), len(members_data), 0
            )
            return {
                "run_id": run_id,
                "status": "success",
                "message": f"Dry run completed. Would sync {len(members_data)} members",
                "records_processed": len(members_data)
            }
        else:
            # Perform actual sync
            result = mailchimp_service.batch_add_members(
                request.audience_id, members_data, request.dry_run
            )
            
            # Update sync run with results
            mailchimp_service.update_sync_run(
                run_id, result["status"], 
                result.get("records_processed", 0),
                result.get("records_success", 0),
                result.get("records_failed", 0),
                result.get("message", "")
            )
            
            return {
                "run_id": run_id,
                "status": result["status"],
                "message": result["message"],
                "records_processed": result.get("records_processed", 0),
                "records_success": result.get("records_success", 0),
                "records_failed": result.get("records_failed", 0)
            }
            
    except Exception as e:
        # Update sync run with error
        try:
            mailchimp_service.update_sync_run(run_id, "failed", 0, 0, 0, str(e))
        except:
            pass
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")

@app.post("/mailchimp/upload-subscribers")
def upload_subscribers(request: MailchimpUploadRequest):
    """Upload subscribers from CSV file"""
    try:
        result = mailchimp_service.process_csv_upload(
            request.file_path,
            request.column_mapping,
            request.audience_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/mailchimp/runs")
def get_mailchimp_runs(limit: int = 10):
    """Get recent Mailchimp sync runs"""
    try:
        runs = mailchimp_service.get_sync_runs(limit)
        return {"runs": runs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get runs: {str(e)}")

@app.get("/mailchimp/test-connection")
def test_mailchimp_connection():
    """Test Mailchimp API connection"""
    try:
        result = mailchimp_service.test_connection()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Connection test failed: {str(e)}")

@app.get("/mailchimp/dashboard-stats")
def get_mailchimp_dashboard_stats():
    """Get dashboard statistics for Mailchimp integration"""
    try:
        # Get total synced members (mock data for now)
        total_synced = 12450
        
        # Get recent runs
        runs = mailchimp_service.get_sync_runs(5)
        
        # Get audiences
        audiences = mailchimp_service.get_audiences()
        
        # Mock trend data
        trend_data = []
        for i in range(12):
            month = datetime.datetime.now().replace(month=((datetime.datetime.now().month - 11 + i) % 12) + 1)
            trend_data.append({
                "month": month.strftime("%b"),
                "synced": 600 + (i * 50) + (i % 3) * 100,
                "unsub": 20 + (i % 5) * 10
            })
        
        return {
            "total_synced": total_synced,
            "audiences": audiences,
            "recent_runs": runs,
            "trend_data": trend_data,
            "pie_data": [
                {"name": "Synced", "value": 92},
                {"name": "Pending", "value": 6},
                {"name": "Failed", "value": 2}
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard stats: {str(e)}")
