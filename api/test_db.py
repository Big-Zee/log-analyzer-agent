"""
Quick DB connection test — run from the api/ directory:
    python test_db.py
"""
import json
import pyodbc
from pathlib import Path

# Load connection string from local.settings.json
settings_path = Path(__file__).parent / "local.settings.json"
with open(settings_path) as f:
    settings = json.load(f)

conn_str = settings["Values"]["AZURE_SQL_CONNECTION_STRING"]

print("Connecting to Azure SQL...")
conn = pyodbc.connect(conn_str)
cursor = conn.cursor()
cursor.execute("SELECT @@VERSION")
row = cursor.fetchone()
print("Connected successfully!")
print(f"SQL Server version: {row[0][:80]}...\n")

# List all user tables
cursor.execute("""
    SELECT TABLE_SCHEMA, TABLE_NAME
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_TYPE = 'BASE TABLE'
    ORDER BY TABLE_SCHEMA, TABLE_NAME
""")
tables = cursor.fetchall()
print(f"Tables found ({len(tables)}):")
for schema, table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM [{schema}].[{table}]")
    count = cursor.fetchone()[0]
    print(f"  {schema}.{table}  —  {count:,} rows")

conn.close()
