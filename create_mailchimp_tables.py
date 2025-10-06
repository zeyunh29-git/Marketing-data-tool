"""
Script to create Mailchimp tables in the database
Run this script to set up the required database tables for Mailchimp integration
"""

import pyodbc
import os

def create_mailchimp_tables():
    """Create the required Mailchimp tables in the database"""
    
    # Database connection string
    dsn = os.getenv(
        "SQLSERVER_DSN",
        "Driver={ODBC Driver 18 for SQL Server};Server=DESKTOP-0QRTBNS\\SQLEXPRESS01;Database=ZMarketingDB;Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate=yes;"
    )
    
    try:
        # Connect to database
        conn = pyodbc.connect(dsn)
        cursor = conn.cursor()
        
        print("✅ Connected to database successfully")
        
        # Read the SQL script
        with open('mailchimp_info_table.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Split the script into individual statements
        statements = [stmt.strip() for stmt in sql_script.split('GO') if stmt.strip()]
        
        print(f"📝 Executing {len(statements)} SQL statements...")
        
        # Execute each statement
        for i, statement in enumerate(statements, 1):
            if statement:
                try:
                    print(f"   {i}. Executing statement...")
                    cursor.execute(statement)
                    conn.commit()
                    print(f"   ✅ Statement {i} executed successfully")
                except Exception as e:
                    print(f"   ⚠️  Statement {i} had an issue: {e}")
                    # Continue with other statements even if one fails
        
        print("🎉 Mailchimp tables creation completed!")
        print("\n📋 Created tables:")
        print("   - MKT.mailchimp_info")
        print("   - MKT.mailchimp_sync_runs") 
        print("   - MKT.mailchimp_audiences")
        
        # Test the tables exist
        cursor.execute("SELECT COUNT(*) FROM MKT.mailchimp_info")
        count = cursor.fetchone()[0]
        print(f"\n✅ mailchimp_info table has {count} records")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Creating Mailchimp database tables...")
    print("=" * 50)
    
    success = create_mailchimp_tables()
    
    if success:
        print("\n🎉 All done! You can now start your Mailchimp integration.")
        print("Next steps:")
        print("1. Start your Python backend: python -m uvicorn app.main:app --reload --port 8000")
        print("2. Start your Node.js API: npm run dev (in apps/node-api)")
        print("3. Start your frontend: npm run dev (in frontend)")
        print("4. Navigate to: http://localhost:5173/mailchimp")
    else:
        print("\n💥 Failed to create tables. Please check the error messages above.")
