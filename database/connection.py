
import pyodbc
from config import DB_CONFIG


def get_connection():
    try:
        connection_string = (
            f"DRIVER={{{DB_CONFIG['driver']}}};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            "Trusted_Connection=yes;"
            f"Encrypt={DB_CONFIG['encrypt']};"
            f"TrustServerCertificate="
            f"{DB_CONFIG['trust_server_certificate']};"
        )

        connection = pyodbc.connect(
            connection_string,
            timeout=10
        )

        return connection

    except pyodbc.Error as error:
        print("Lỗi kết nối SQL Server:", error)
        return None


def test_connection():
    connection = get_connection()

    if connection is None:
        print("Kết nối thất bại!")
        return

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT DB_NAME()")

        result = cursor.fetchone()

        print("Kết nối SQL Server thành công!")
        print("Database:", result[0])

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    test_connection()
