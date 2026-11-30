
"""Tests for the integrated stock backtesting runner."""

import unittest
from unittest.mock import patch

import pandas as pd

from src.backtest_runner import run_stock_backtest


class TestBacktestRunner(unittest.TestCase):

    def setUp(self):
        self.sample_data = pd.DataFrame({
            "trade_date": [
                "2026-11-23",
                "2026-11-24",
                "2026-11-25",
            ],
            "open": [100, 105, 115],
            "close": [102, 108, 118],
            "signal": ["BUY", "SELL", "HOLD"],
        })

    @patch("src.backtest_runner.analyze_stock")
    def test_complete_backtest_pipeline(self, mock_analysis):

        mock_analysis.return_value = self.sample_data

        result = run_stock_backtest(
            "RELIANCE.NS",
            initial_capital=1000,
            quantity=1,
            transaction_cost=0,
        )

        self.assertEqual(result["symbol"], "RELIANCE.NS")
        self.assertEqual(len(result["trades"]), 1)

        self.assertEqual(
            result["metrics"]["total_trades"],
            1,
        )

        self.assertEqual(
            result["trades"].iloc[0]["profit_loss"],
            10,
        )

    @patch("src.backtest_runner.analyze_stock")
    def test_analysis_parameters_are_forwarded(self, mock_analysis):

        mock_analysis.return_value = self.sample_data

        run_stock_backtest(
            "RELIANCE.NS",
            start_date="2026-11-01",
            end_date="2026-11-30",
            short_period=2,
            long_period=3,
            rsi_period=3,
        )

        mock_analysis.assert_called_once_with(
            "RELIANCE.NS",
            start_date="2026-11-01",
            end_date="2026-11-30",
            short_period=2,
            long_period=3,
            rsi_period=3,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
