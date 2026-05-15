import sqlite3
import pymssql
import os
from dotenv import load_dotenv

load_dotenv()

# Local SQLite connection
sqlite_db = "database/otakuzone.db"
sqlite_conn = sqlite3.connect(sqlite_db)
sqlite_cursor = sqlite_conn.cursor()

# Extract values from connection string
server = "otakuzone-server.database.windows.net"
user = "azureadmin"
password = "Otakuzone_123"
database = "otakuzone-db"

# Azure SQL connection
try:
    azure_conn = pymssql.connect(
        server=server,
        user=user,
        password=password,
        database=database,
        timeout=30
    )
    azure_cursor = azure_conn.cursor()
    print("✅ Connected to Azure SQL!")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    exit(1)

# Function to map SQLite types to SQL Server types
def map_sqlite_to_mssql(sqlite_type):
    """Convert SQLite data types to SQL Server data types"""
    sqlite_type_upper = sqlite_type.upper()
    
    if 'INT' in sqlite_type_upper:
        return 'INT'
    elif 'CHAR' in sqlite_type_upper or 'CLOB' in sqlite_type_upper or 'TEXT' in sqlite_type_upper:
        return 'NVARCHAR(MAX)'
    elif 'BLOB' in sqlite_type_upper:
        return 'VARBINARY(MAX)'
    elif 'REAL' in sqlite_type_upper or 'FLOA' in sqlite_type_upper or 'DOUB' in sqlite_type_upper:
        return 'FLOAT'
    elif 'NUMERIC' in sqlite_type_upper or 'DECIMAL' in sqlite_type_upper:
        return 'DECIMAL(18, 10)'
    elif 'DATE' in sqlite_type_upper or 'TIME' in sqlite_type_upper:
        return 'DATETIME'
    else:
        return 'NVARCHAR(MAX)'  # Default fallback

# Get all tables from SQLite
sqlite_cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table';"
)
tables = sqlite_cursor.fetchall()

# Skip system tables
skip_tables = {'sqlite_sequence', 'sqlite_stat1', 'sqlite_stat3', 'sqlite_stat4'}

for table_name in tables:
    table = table_name[0]
    
    # Skip SQLite system tables
    if table in skip_tables:
        print(f"⏭️  Skipping system table: {table}")
        continue
    
    print(f"Migrating table: {table}")
    
    # Get schema
    sqlite_cursor.execute(f"PRAGMA table_info({table})")
    columns = sqlite_cursor.fetchall()
    
    # Create table in Azure SQL with proper type mapping
    schema = ", ".join([
        f"[{col[1]}] {map_sqlite_to_mssql(col[2])}"
        for col in columns
    ])
    
    create_query = f"IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='{table}') CREATE TABLE [{table}] ({schema})"
    
    try:
        azure_cursor.execute(create_query)
        azure_conn.commit()
        print(f"  ✓ Table created")
    except Exception as e:
        print(f"  ❌ Error creating table: {e}")
        continue
    
    # Copy data
    sqlite_cursor.execute(f"SELECT * FROM {table}")
    rows = sqlite_cursor.fetchall()
    
    if rows:
        # Use %s instead of ? for pymssql
        placeholders = ", ".join(["%s" for _ in columns])
        insert_query = f"INSERT INTO [{table}] VALUES ({placeholders})"
        
        error_count = 0
        for row in rows:
            try:
                azure_cursor.execute(insert_query, row)
            except Exception as e:
                error_count += 1
                print(f"  ⚠️  Error inserting row: {e}")
        
        azure_conn.commit()
        print(f"  ✓ Inserted {len(rows) - error_count}/{len(rows)} rows")
    else:
        print(f"  ✓ No rows to insert")

sqlite_conn.close()
azure_conn.close()
print("\n✅ Migration complete!")