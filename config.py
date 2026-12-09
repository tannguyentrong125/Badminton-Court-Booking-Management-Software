
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "driver": os.getenv(
        "DB_DRIVER",
        "ODBC Driver 18 for SQL Server"
    ),
    "server": os.getenv("DB_SERVER", "localhost"),
    "database": os.getenv(
        "DB_NAME",
        "badminton_booking_software"
    ),
    "trusted_connection": os.getenv(
        "DB_TRUSTED_CONNECTION",
        "yes"
    ),
    "username": os.getenv("DB_USERNAME", ""),
    "password": os.getenv("DB_PASSWORD", ""),
    "encrypt": os.getenv("DB_ENCRYPT", "yes"),
    "trust_server_certificate": os.getenv(
        "DB_TRUST_SERVER_CERTIFICATE",
        "yes"
    )
}
