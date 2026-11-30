
"""Tests for the trading signal engine."""

import unittest
import pandas as pd

from src.signals import generate_trading_signals


class TestTradingSignals(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "close": [
                100, 101, 102, 103, 104,
                105, 106, 107, 108, 109,
                110, 111, 112, 113, 114,
                115, 116, 117, 118, 119,
                120, 121, 122, 123, 124,
            ]
        })

    def test_signal_dataframe_contains_indicators(self):
        result = generate_trading_signals(
            self.data,
            short_period=3,
            long_period=5,
            rsi_period=3,
        )

        expected_columns = [
            "short_sma",
            "long_sma",
            "ema",
            "rsi",
            "signal",
        ]

        for column in expected_columns:
            self.assertIn(column, result.columns)

    def test_signal_values_are_valid(self):
        result = generate_trading_signals(
            self.data,
            short_period=3,
            long_period=5,
            rsi_period=3,
        )

        valid_signals = {"BUY", "SELL", "HOLD"}

        self.assertTrue(
            set(result["signal"]).issubset(valid_signals)
        )


    def test_bullish_and_bearish_crossovers(self):
        # This price sequence creates both bullish and bearish crossovers.
        crossover_data = pd.DataFrame({
            "close": [
                100, 99, 98, 99, 100,
                101, 100, 99, 98, 97,
                98, 99, 100,
            ]
        })

        result = generate_trading_signals(
            crossover_data,
            short_period=2,
            long_period=3,
            rsi_period=3,
        )

        # A bullish crossover should generate BUY.
        self.assertEqual(result["signal"].iloc[4], "BUY")

        # A bearish crossover should generate SELL.
        self.assertEqual(result["signal"].iloc[7], "SELL")


    def test_empty_data_raises_error(self):
        with self.assertRaises(ValueError):
            generate_trading_signals(pd.DataFrame())

    def test_invalid_period_raises_error(self):
        with self.assertRaises(ValueError):
            generate_trading_signals(
                self.data,
                short_period=50,
                long_period=20,
            )

    def test_missing_close_column_raises_error(self):
        invalid_data = pd.DataFrame({
            "open": [100, 110, 120]
        })

        with self.assertRaises(ValueError):
            generate_trading_signals(invalid_data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
