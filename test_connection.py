from db_config import connect_db

try:
    conn = connect_db()
    print("Database connected successfully!")
    conn.close()
except Exception as e:
    print(f"Failed to connect to the database: {e}")