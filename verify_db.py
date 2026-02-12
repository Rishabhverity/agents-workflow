import sqlite3
import os

DATABASE_FILE = 'app_database.db'

print("=" * 60)
print("DATABASE VERIFICATION REPORT")
print("=" * 60)

# Check if database file exists
if os.path.exists(DATABASE_FILE):
    db_size = os.path.getsize(DATABASE_FILE)
    print(f"\n✓ Database file exists: {DATABASE_FILE}")
    print(f"  Size: {db_size} bytes ({db_size/1024:.2f} KB)")
else:
    print(f"\n✗ Database file not found: {DATABASE_FILE}")
    exit(1)

# Connect to database
try:
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    print("\n✓ Database connection successful")
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = [row[0] for row in cursor.fetchall()]
    
    print(f"\n✓ Found {len(tables)} tables:")
    print("-" * 60)
    
    # Get row count for each table
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        count = cursor.fetchone()[0]
        print(f"  • {table:20s} : {count} rows")
    
    # Get schema for each table
    print("\n" + "=" * 60)
    print("TABLE SCHEMAS")
    print("=" * 60)
    
    for table in tables:
        print(f"\n{table}:")
        cursor.execute(f"PRAGMA table_info({table});")
        columns = cursor.fetchall()
        for col in columns:
            col_id, col_name, col_type, not_null, default_val, pk = col
            pk_marker = " [PRIMARY KEY]" if pk else ""
            nullable = "" if not_null else " (nullable)"
            print(f"  - {col_name}: {col_type}{pk_marker}{nullable}")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✓ DATABASE IS CONNECTED AND OPERATIONAL")
    print("=" * 60)
    
except Exception as e:
    print(f"\n✗ Database error: {str(e)}")
    exit(1)
