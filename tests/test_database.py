
import sqlite3
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = PROJECT_ROOT / "db" / "schema.sql"


class TestDatabase(unittest.TestCase):

    def setUp(self):
        """Create a fresh temporary database for each test."""

        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test.db"

        self.connection = sqlite3.connect(db_path)
        self.connection.execute("PRAGMA foreign_keys = ON")

        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            self.connection.executescript(file.read())

    def tearDown(self):
        """Close and remove the temporary database."""

        self.connection.close()
        self.temp_dir.cleanup()

    def insert_stock(self):
        self.connection.execute(
            """
            INSERT INTO stocks (symbol, company_name, exchange)
            VALUES (?, ?, ?)
            """,
            ("RELIANCE.NS", "Reliance Industries", "NSE")
        )

    def insert_price(self):
        self.connection.execute(
            """
            INSERT INTO historical_prices
            (symbol, trade_date, open, high, low, close, adj_close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            ("RELIANCE.NS", "2026-11-27", 1400, 1450, 1390,
             1430, 1430, 100000)
        )

    def test_tables_created(self):
        tables = self.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

        table_names = [row[0] for row in tables]

        self.assertIn("stocks", table_names)
        self.assertIn("historical_prices", table_names)

    def test_insert_stock_and_price(self):
        self.insert_stock()
        self.insert_price()

        result = self.connection.execute(
            """
            SELECT symbol, close, volume
            FROM historical_prices
            """
        ).fetchone()

        self.assertEqual(result, ("RELIANCE.NS", 1430.0, 100000))

    def test_duplicate_daily_price_rejected(self):
        self.insert_stock()
        self.insert_price()

        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_price()

    def test_unknown_stock_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_price()

    def test_invalid_price_rejected(self):
        self.insert_stock()

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """
                INSERT INTO historical_prices
                (symbol, trade_date, open, high, low, close, volume)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                ("RELIANCE.NS", "2026-11-28",
                 -100, 150, 90, 120, 5000)
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
