
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from db import operations


class TestDatabaseOperations(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        self.connection_patch = patch(
            "db.operations.get_connection",
            side_effect=self.get_test_connection,
        )
        self.connection_patch.start()

        import sqlite3
        self.sqlite3 = sqlite3

        conn = self.get_test_connection()
        schema_path = Path(__file__).resolve().parent.parent / "db" / "schema.sql"

        with open(schema_path, encoding="utf-8") as file:
            conn.executescript(file.read())

        conn.close()

    def get_test_connection(self):
        conn = self.sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def tearDown(self):
        self.connection_patch.stop()
        self.temp_dir.cleanup()

    def test_add_and_get_stock(self):
        operations.add_stock(
            "reliance.ns",
            "Reliance Industries",
            "NSE",
        )

        stock = operations.get_stock("RELIANCE.NS")

        self.assertEqual(stock["symbol"], "RELIANCE.NS")
        self.assertEqual(stock["company_name"], "Reliance Industries")

    def test_save_and_get_prices(self):
        operations.add_stock("RELIANCE.NS", "Reliance Industries", "NSE")

        count = operations.save_historical_prices([
            {
                "symbol": "RELIANCE.NS",
                "trade_date": "2026-11-27",
                "open": 1400,
                "high": 1450,
                "low": 1390,
                "close": 1430,
                "adj_close": 1430,
                "volume": 100000,
            }
        ])

        prices = operations.get_historical_prices("RELIANCE.NS")

        self.assertEqual(count, 1)
        self.assertEqual(len(prices), 1)
        self.assertEqual(prices[0]["close"], 1430)

    def test_duplicate_price_updates_existing_record(self):
        operations.add_stock("RELIANCE.NS")

        record = {
            "symbol": "RELIANCE.NS",
            "trade_date": "2026-11-27",
            "open": 1400,
            "high": 1450,
            "low": 1390,
            "close": 1430,
            "volume": 100000,
        }

        operations.save_historical_prices([record])

        updated_record = record.copy()
        updated_record["close"] = 1440

        operations.save_historical_prices([updated_record])

        prices = operations.get_historical_prices("RELIANCE.NS")

        self.assertEqual(len(prices), 1)
        self.assertEqual(prices[0]["close"], 1440)

    def test_date_filter(self):
        operations.add_stock("RELIANCE.NS")

        records = [
            {
                "symbol": "RELIANCE.NS",
                "trade_date": date,
                "open": 1400,
                "high": 1450,
                "low": 1390,
                "close": 1430,
                "volume": 100000,
            }
            for date in ["2026-11-26", "2026-11-27"]
        ]

        operations.save_historical_prices(records)

        prices = operations.get_historical_prices(
            "RELIANCE.NS",
            start_date="2026-11-27",
        )

        self.assertEqual(len(prices), 1)
        self.assertEqual(prices[0]["trade_date"], "2026-11-27")

    def test_delete_stock(self):
        operations.add_stock("RELIANCE.NS")
        operations.save_historical_prices([{
            "symbol": "RELIANCE.NS",
            "trade_date": "2026-11-27",
            "open": 1400,
            "high": 1450,
            "low": 1390,
            "close": 1430,
            "volume": 100000,
        }])

        deleted = operations.delete_stock("RELIANCE.NS")

        self.assertTrue(deleted)
        self.assertIsNone(operations.get_stock("RELIANCE.NS"))
        self.assertEqual(
            operations.get_historical_prices("RELIANCE.NS"),
            [],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
