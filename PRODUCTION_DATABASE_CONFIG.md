# Production Database Configuration Guide

## 🔍 Current Configuration

Your project currently uses these database settings:

### Development Settings (Current):
- **Server**: `DESKTOP-0QRTBNS\\SQLEXPRESS01`
- **Database**: `ZMarketingDB`
- **Authentication**: Windows Integrated Security
- **Encryption**: Yes (with TrustServerCertificate=yes)

## 🚀 Production Configuration Options

### Option 1: Environment Variables (Recommended)

Create a `.env` file in your project root:

```bash
# Production Database Configuration
SQLSERVER_DSN=Driver={ODBC Driver 18 for SQL Server};Server=YOUR_PRODUCTION_SERVER;Database=YOUR_PRODUCTION_DB;Uid=YOUR_USERNAME;Pwd=YOUR_PASSWORD;Encrypt=yes;TrustServerCertificate=no;

# Marketing Design App Database
MARKETING_DB_SERVER=YOUR_PRODUCTION_SERVER
MARKETING_DB_NAME=YOUR_PRODUCTION_DB
MARKETING_DB_USER=YOUR_USERNAME
MARKETING_DB_PASSWORD=YOUR_PASSWORD
```

### Option 2: Direct Configuration Update

#### For Python Backend (`apps/py-exec/app/main.py`):
```python
# Production Database Configuration
SQLSERVER_DSN = os.getenv(
    "SQLSERVER_DSN",
    "Driver={ODBC Driver 18 for SQL Server};Server=YOUR_PRODUCTION_SERVER;Database=YOUR_PRODUCTION_DB;Uid=YOUR_USERNAME;Pwd=YOUR_PASSWORD;Encrypt=yes;TrustServerCertificate=no;"
)
```

#### For Marketing Design App (`apps/marketing-design/app.py`):
```python
# Production Database Configuration
server = os.getenv("MARKETING_DB_SERVER", "YOUR_PRODUCTION_SERVER")
database = os.getenv("MARKETING_DB_NAME", "YOUR_PRODUCTION_DB")
username = os.getenv("MARKETING_DB_USER", "YOUR_USERNAME")
password = os.getenv("MARKETING_DB_PASSWORD", "YOUR_PASSWORD")

app.config['SQLALCHEMY_DATABASE_URI'] = f'mssql+pyodbc://{username}:{password}@{server}/{database}?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes&TrustServerCertificate=no'
```

## 🔧 Production Connection String Examples

### SQL Server with Username/Password:
```
Driver={ODBC Driver 18 for SQL Server};Server=prod-server.company.com;Database=MarketingDB;Uid=marketing_user;Pwd=secure_password;Encrypt=yes;TrustServerCertificate=no;
```

### SQL Server with Windows Authentication:
```
Driver={ODBC Driver 18 for SQL Server};Server=prod-server.company.com;Database=MarketingDB;Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate=no;
```

### SQL Server with Specific Port:
```
Driver={ODBC Driver 18 for SQL Server};Server=prod-server.company.com,1433;Database=MarketingDB;Uid=marketing_user;Pwd=secure_password;Encrypt=yes;TrustServerCertificate=no;
```

### Azure SQL Database:
```
Driver={ODBC Driver 18 for SQL Server};Server=tcp:your-server.database.windows.net,1433;Database=MarketingDB;Uid=marketing_user;Pwd=secure_password;Encrypt=yes;TrustServerCertificate=no;
```

## 🔒 Security Best Practices

### 1. Environment Variables
- **Never hardcode credentials** in source code
- **Use environment variables** for sensitive data
- **Use .env files** for local development
- **Use secure secret management** for production

### 2. Connection Security
- **Always use encryption** (`Encrypt=yes`)
- **Use trusted certificates** (`TrustServerCertificate=no` in production)
- **Use strong passwords** for database users
- **Limit database user permissions** to minimum required

### 3. Production Settings
```bash
# Production Environment Variables
SQLSERVER_DSN=Driver={ODBC Driver 18 for SQL Server};Server=prod-server.company.com;Database=MarketingDB;Uid=marketing_user;Pwd=STRONG_PASSWORD;Encrypt=yes;TrustServerCertificate=no;
```

## 🚀 Deployment Steps

### Step 1: Update Configuration
1. **Create `.env` file** with production settings
2. **Update connection strings** in both apps
3. **Test connection** to production database

### Step 2: Database Setup
1. **Create production database** with required tables
2. **Set up database user** with appropriate permissions
3. **Configure firewall rules** for database access

### Step 3: Application Deployment
1. **Set environment variables** on production server
2. **Install required ODBC drivers** on production server
3. **Test application connectivity** to database

## 🔍 Testing Database Connection

### Test Python Backend:
```python
# Test connection in Python
import pyodbc
import os

SQLSERVER_DSN = os.getenv("SQLSERVER_DSN", "your_connection_string")
try:
    conn = pyodbc.connect(SQLSERVER_DSN)
    print("✅ Database connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Database connection failed: {e}")
```

### Test Marketing Design App:
```python
# Test connection in Flask app
from sqlalchemy import create_engine
import os

server = os.getenv("MARKETING_DB_SERVER", "your_server")
database = os.getenv("MARKETING_DB_NAME", "your_database")
username = os.getenv("MARKETING_DB_USER", "your_username")
password = os.getenv("MARKETING_DB_PASSWORD", "your_password")

connection_string = f'mssql+pyodbc://{username}:{password}@{server}/{database}?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes&TrustServerCertificate=no'

try:
    engine = create_engine(connection_string)
    connection = engine.connect()
    print("✅ Database connection successful!")
    connection.close()
except Exception as e:
    print(f"❌ Database connection failed: {e}")
```

## 📋 Production Checklist

- [ ] **Database server** is accessible from application server
- [ ] **ODBC drivers** are installed on production server
- [ ] **Database user** has appropriate permissions
- [ ] **Connection strings** use production settings
- [ ] **Environment variables** are set correctly
- [ ] **SSL/TLS encryption** is enabled
- [ ] **Firewall rules** allow database access
- [ ] **Database backup** strategy is in place
- [ ] **Monitoring** is set up for database health

## 🆘 Troubleshooting

### Common Issues:

1. **"Login failed"** - Check username/password
2. **"Server not found"** - Check server name and network connectivity
3. **"Driver not found"** - Install ODBC Driver 18 for SQL Server
4. **"SSL/TLS error"** - Check certificate settings
5. **"Timeout"** - Check network latency and firewall rules

### Debug Commands:
```bash
# Test network connectivity
ping your-production-server

# Test port connectivity
telnet your-production-server 1433

# Check ODBC drivers
odbcad32.exe
```

## 🎯 Next Steps

1. **Update your configuration** with production database details
2. **Test the connection** using the test scripts above
3. **Deploy to production** with proper environment variables
4. **Monitor database performance** and health

Remember to keep your production database credentials secure and never commit them to version control!

