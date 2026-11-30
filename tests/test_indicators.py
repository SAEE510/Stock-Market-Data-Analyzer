
"""Tests for technical indicators."""

import unittest
import pandas as pd

from src.indicators import (
    calculate_sma,
    calculate_ema,
    calculate_rsi,
)


class TestIndicators(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "close": [
                100, 110, 120, 130, 140,
                150, 160, 170, 180, 190,
                200, 210, 220, 230, 240,
            ]
        })

    def test_sma_calculation(self):
        result = calculate_sma(self.data, period=3)

        self.assertTrue(pd.isna(result["sma"].iloc[0]))
        self.assertEqual(result["sma"].iloc[2], 110)
        self.assertEqual(result["sma"].iloc[4], 130)

    def test_ema_calculation(self):
        result = calculate_ema(self.data, period=3)

        self.assertTrue(pd.isna(result["ema"].iloc[0]))
        self.assertAlmostEqual(
    result["ema"].iloc[2],
    112.5,
)

    def test_rsi_calculation(self):
        result = calculate_rsi(self.data, period=3)

        self.assertTrue(result["rsi"].dropna().between(0, 100).all())

        # Continuously increasing prices produce RSI of 100.
        self.assertEqual(result["rsi"].iloc[-1], 100)

    def test_invalid_period_raises_error(self):
        with self.assertRaises(ValueError):
            calculate_sma(self.data, period=0)

    def test_empty_data_raises_error(self):
        with self.assertRaises(ValueError):
            calculate_sma(pd.DataFrame(), period=3)

    def test_missing_close_column_raises_error(self):
        invalid_data = pd.DataFrame({
            "open": [100, 110, 120]
        })

        with self.assertRaises(ValueError):
            calculate_sma(invalid_data, period=3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
