
"""Tests for stock market data cleaning."""

import unittest
import pandas as pd

from src.data_cleaner import clean_stock_data, load_csv_data


class TestDataCleaner(unittest.TestCase):

    def setUp(self):
        self.valid_data = pd.DataFrame([
            {
                "symbol": "RELIANCE.NS",
                "trade_date": "2026-11-27",
                "open": 1495,
                "high": 1510,
                "low": 1485,
                "close": 1505,
                "adj_close": 1505,
                "volume": 1600000,
            }
        ])

    def test_valid_data_is_cleaned(self):
        result = clean_stock_data(self.valid_data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["symbol"], "RELIANCE.NS")
        self.assertEqual(result.iloc[0]["close"], 1505)

    def test_duplicate_records_are_removed(self):
        duplicate_data = pd.concat(
            [self.valid_data, self.valid_data],
            ignore_index=True,
        )

        result = clean_stock_data(duplicate_data)

        self.assertEqual(len(result), 1)

    def test_invalid_prices_are_removed(self):
        invalid_data = self.valid_data.copy()
        invalid_data.loc[0, "close"] = -100

        result = clean_stock_data(invalid_data)

        self.assertEqual(len(result), 0)

    def test_missing_required_column_raises_error(self):
        incomplete_data = self.valid_data.drop(columns=["close"])

        with self.assertRaises(ValueError):
            clean_stock_data(incomplete_data)

    def test_empty_data_raises_error(self):
        empty_data = pd.DataFrame()

        with self.assertRaises(ValueError):
            clean_stock_data(empty_data)

    def test_csv_file_loads_successfully(self):
        result = load_csv_data("data/sample_stock_data.csv")

        self.assertEqual(len(result), 10)
        self.assertEqual(
            set(result["symbol"]),
            {"RELIANCE.NS", "TCS.NS"},
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
