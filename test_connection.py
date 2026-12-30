from db import get_db_connection

try:
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM employees")
    print("MySQL connected. Total employees:", cursor.fetchone()[0])
    cursor.close()
    connection.close()
except Exception as error:
    print("Connection error:", error)
