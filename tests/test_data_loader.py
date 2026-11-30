
"""Automated tests for Yahoo Finance data loading."""

import unittest
from unittest.mock import patch

import pandas as pd

from src.data_loader import download_stock_data


class TestDataLoader(unittest.TestCase):

    def setUp(self):
        self.sample_response = pd.DataFrame(
            {
                "Date": pd.to_datetime([
                    "2026-11-26",
                    "2026-11-27",
                ]),
                "Open": [1400.0, 1410.0],
                "High": [1450.0, 1460.0],
                "Low": [1390.0, 1400.0],
                "Close": [1430.0, 1440.0],
                "Adj Close": [1430.0, 1440.0],
                "Volume": [100000, 120000],
            }
        )

    @patch("src.data_loader.yf.download")
    def test_download_returns_clean_data(self, mock_download):
        mock_download.return_value = self.sample_response

        result = download_stock_data(
            "RELIANCE.NS",
            "2026-11-01",
            "2026-11-30",
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(result.iloc[0]["symbol"], "RELIANCE.NS")
        self.assertEqual(result.iloc[0]["close"], 1430.0)
        self.assertTrue((result["source"] == "yfinance").all())

    @patch("src.data_loader.yf.download")
    def test_empty_download_raises_error(self, mock_download):
        mock_download.return_value = pd.DataFrame()

        with self.assertRaises(ValueError):
            download_stock_data(
                "RELIANCE.NS",
                "2026-11-01",
                "2026-11-30",
            )

    @patch("src.data_loader.yf.download")
    def test_download_exception_raises_runtime_error(self, mock_download):
        mock_download.side_effect = Exception("Network unavailable")

        with self.assertRaises(RuntimeError):
            download_stock_data(
                "RELIANCE.NS",
                "2026-11-01",
                "2026-11-30",
            )

    def test_invalid_date_range_raises_error(self):
        with self.assertRaises(ValueError):
            download_stock_data(
                "RELIANCE.NS",
                "2026-11-30",
                "2026-11-01",
            )

    def test_empty_symbol_raises_error(self):
        with self.assertRaises(ValueError):
            download_stock_data(
                "   ",
                "2026-11-01",
                "2026-11-30",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
