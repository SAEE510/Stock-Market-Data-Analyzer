
"""Tests for the stock analysis pipeline."""

import unittest
from unittest.mock import patch

import pandas as pd

from src.analysis import analyze_stock


class TestStockAnalysis(unittest.TestCase):

    def setUp(self):
        self.sample_records = [
            {
                "symbol": "RELIANCE.NS",
                "trade_date": f"2026-11-{day:02d}",
                "open": 100 + day,
                "high": 102 + day,
                "low": 99 + day,
                "close": 100 + day,
                "adj_close": 100 + day,
                "volume": 100000,
                "source": "csv",
            }
            for day in range(1, 11)
        ]

    @patch("src.analysis.get_historical_prices")
    def test_analysis_returns_indicators_and_signals(self, mock_prices):

        mock_prices.return_value = self.sample_records

        result = analyze_stock(
            "RELIANCE.NS",
            short_period=2,
            long_period=3,
            rsi_period=3,
        )

        self.assertEqual(len(result), 10)
        self.assertIn("short_sma", result.columns)
        self.assertIn("long_sma", result.columns)
        self.assertIn("ema", result.columns)
        self.assertIn("rsi", result.columns)
        self.assertIn("signal", result.columns)

        mock_prices.assert_called_once_with(
            "RELIANCE.NS",
            start_date=None,
            end_date=None,
        )

    @patch("src.analysis.get_historical_prices")
    def test_missing_stock_data_raises_error(self, mock_prices):

        mock_prices.return_value = []

        with self.assertRaises(ValueError):
            analyze_stock("UNKNOWN.NS")

    @patch("src.analysis.get_historical_prices")
    def test_date_filters_are_passed_to_database(self, mock_prices):

        mock_prices.return_value = self.sample_records

        analyze_stock(
            "RELIANCE.NS",
            start_date="2026-11-01",
            end_date="2026-11-30",
            short_period=2,
            long_period=3,
            rsi_period=3,
        )

        mock_prices.assert_called_once_with(
            "RELIANCE.NS",
            start_date="2026-11-01",
            end_date="2026-11-30",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
