import pyodbc

SERVER = r"YOUR_SERVER_NAME"
DATABASE = "YOUR_DATABASE_NAME"

connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    "Trusted_Connection=yes;"
)

try:
    conn = pyodbc.connect(connection_string, timeout=5)
    cursor = conn.cursor()

    cursor.execute("SELECT DB_NAME()")
    database = cursor.fetchone()[0]

    cursor.execute("SELECT 1")
    result = cursor.fetchone()[0]

    print("DATABASE CONNECTION: SUCCESS")
    print("Database:", database)
    print("Test query:", result)

    conn.close()

except Exception as e:
    print("DATABASE CONNECTION: FAILED")
    print(e)