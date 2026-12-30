import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv


# Load the .env file from this project's folder, regardless of where the
# command prompt is currently opened.
ENV_FILE = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_FILE)


def get_db_connection():
    """Create and return a MySQL connection using the project's .env settings."""
    config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "workforce_analytics"),
        "connection_timeout": 15,
    }
    return mysql.connector.connect(**config)
