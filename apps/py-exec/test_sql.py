import os, pyodbc
dsn = os.getenv("SQLSERVER_DSN")
print("Using DSN:", dsn)
cn = pyodbc.connect(dsn)
cur = cn.cursor()
cur.execute("SELECT DB_NAME() AS db, SUSER_SNAME() AS suser")
print(cur.fetchone())
cn.close()
