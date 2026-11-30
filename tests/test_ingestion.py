
"""Tests for the stock data ingestion pipeline."""

import sqlite3
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src.ingestion import ingest_from_csv, ingest_from_yahoo


class TestIngestion(unittest.TestCase):

    def setUp(self):
        # Create a temporary database for testing.
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_stock_market.db"

        # Create tables using the project's actual schema.
        schema_path = Path("db/schema.sql")
        schema = schema_path.read_text(encoding="utf-8")

        connection = sqlite3.connect(self.db_path)

        try:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.executescript(schema)
            connection.commit()
        finally:
            connection.close()

        # Make database operations use the temporary database.
        self.connection_patcher = patch(
            "db.operations.get_connection",
            side_effect=self.get_test_connection,
        )
        self.connection_patcher.start()

    def tearDown(self):
        self.connection_patcher.stop()
        self.temp_dir.cleanup()

    def get_test_connection(self):
        """Return a connection to the temporary test database."""

        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def get_count(self, query):
        """Run a count query and always close the connection."""

        connection = sqlite3.connect(self.db_path)

        try:
            return connection.execute(query).fetchone()[0]
        finally:
            connection.close()

    def test_csv_ingestion_saves_stocks_and_prices(self):
        result = ingest_from_csv("data/sample_stock_data.csv")

        self.assertEqual(result["records_saved"], 10)
        self.assertEqual(
            result["symbols"],
            ["RELIANCE.NS", "TCS.NS"],
        )

        stock_count = self.get_count(
            "SELECT COUNT(*) FROM stocks"
        )

        price_count = self.get_count(
            "SELECT COUNT(*) FROM historical_prices"
        )

        self.assertEqual(stock_count, 2)
        self.assertEqual(price_count, 10)

    def test_repeated_csv_ingestion_does_not_duplicate_records(self):
        ingest_from_csv("data/sample_stock_data.csv")
        ingest_from_csv("data/sample_stock_data.csv")

        price_count = self.get_count(
            "SELECT COUNT(*) FROM historical_prices"
        )

        self.assertEqual(price_count, 10)

    @patch("src.ingestion.download_stock_data")
    def test_yahoo_ingestion_saves_downloaded_data(self, mock_download):

        sample_data = pd.DataFrame([
            {
                "symbol": "RELIANCE.NS",
                "trade_date": "2026-11-26",
                "open": 1400.0,
                "high": 1450.0,
                "low": 1390.0,
                "close": 1430.0,
                "adj_close": 1430.0,
                "volume": 100000,
                "source": "yfinance",
            },
            {
                "symbol": "RELIANCE.NS",
                "trade_date": "2026-11-27",
                "open": 1410.0,
                "high": 1460.0,
                "low": 1400.0,
                "close": 1440.0,
                "adj_close": 1440.0,
                "volume": 120000,
                "source": "yfinance",
            },
        ])

        mock_download.return_value = sample_data

        result = ingest_from_yahoo(
            "RELIANCE.NS",
            "2026-11-01",
            "2026-11-30",
        )

        self.assertEqual(result["records_saved"], 2)
        self.assertEqual(result["source"], "yfinance")

        stock_count = self.get_count(
            "SELECT COUNT(*) FROM stocks"
        )

        price_count = self.get_count(
            "SELECT COUNT(*) FROM historical_prices"
        )

        self.assertEqual(stock_count, 1)
        self.assertEqual(price_count, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
