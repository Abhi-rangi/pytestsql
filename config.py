"""Configuration for MySQL connection.

Values come from environment variables. We also load a local `.env`
file (using python-dotenv) so you can just edit `.env` when testing
locally.
"""
import os

from dotenv import load_dotenv


load_dotenv()


# Defaults for local MySQL (match your local setup)
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "test_db"),
    "charset": "utf8mb4",
}

