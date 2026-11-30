
"""Database connection and initialization for Stock Market Data Analyzer."""

import sqlite3
from pathlib import Path


# Find the main project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Define database and schema file locations
DB_PATH = PROJECT_ROOT / "data" / "stock_market.db"
SCHEMA_PATH = PROJECT_ROOT / "db" / "schema.sql"


def get_connection():
    """Create and return a connection to the SQLite database."""

    # Ensure the data directory exists
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    # Enable foreign key enforcement for this connection
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create database tables using the SQL schema file."""

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Database schema file not found: {SCHEMA_PATH}"
        )

    connection = get_connection()

    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
            schema = schema_file.read()

        connection.executescript(schema)
        connection.commit()

        print("Database initialized successfully!")
        print(f"Database location: {DB_PATH}")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
