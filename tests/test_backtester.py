
"""Tests for the historical stock backtesting engine."""

import unittest
import pandas as pd

from src.backtester import backtest_strategy


class TestBacktester(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "trade_date": [
                "2026-11-23",
                "2026-11-24",
                "2026-11-25",
                "2026-11-26",
                "2026-11-27",
            ],
            "open": [100, 105, 110, 115, 120],
            "close": [102, 108, 112, 118, 125],
            "signal": ["BUY", "HOLD", "SELL", "HOLD", "HOLD"],
        })

    def test_buy_and_sell_execution(self):
        result = backtest_strategy(
            self.data,
            initial_capital=1000,
            quantity=1,
            transaction_cost=0,
        )

        trades = result["trades"]

        self.assertEqual(len(trades), 1)
        self.assertEqual(trades.iloc[0]["entry_price"], 105)
        self.assertEqual(trades.iloc[0]["exit_price"], 115)
        self.assertEqual(trades.iloc[0]["profit_loss"], 10)

    def test_final_equity(self):
        result = backtest_strategy(
            self.data,
            initial_capital=1000,
            quantity=1,
            transaction_cost=0,
        )

        self.assertAlmostEqual(
            result["metrics"]["final_equity"],
            1010,
        )

    def test_transaction_costs_reduce_profit(self):
        result = backtest_strategy(
            self.data,
            initial_capital=1000,
            quantity=1,
            transaction_cost=0.01,
        )

        self.assertAlmostEqual(
            result["trades"].iloc[0]["profit_loss"],
            7.8,
        )

    def test_open_position_is_marked_to_market(self):
        data = pd.DataFrame({
            "trade_date": ["2026-11-23", "2026-11-24"],
            "open": [100, 105],
            "close": [100, 110],
            "signal": ["BUY", "HOLD"],
        })

        result = backtest_strategy(
            data,
            initial_capital=1000,
            quantity=2,
            transaction_cost=0,
        )

        self.assertTrue(result["metrics"]["open_position"])
        self.assertEqual(
            result["metrics"]["final_equity"],
            1010,
        )

    def test_empty_data_raises_error(self):
        with self.assertRaises(ValueError):
            backtest_strategy(pd.DataFrame())

    def test_invalid_capital_raises_error(self):
        with self.assertRaises(ValueError):
            backtest_strategy(
                self.data,
                initial_capital=0,
            )

    def test_invalid_transaction_cost_raises_error(self):
        with self.assertRaises(ValueError):
            backtest_strategy(
                self.data,
                transaction_cost=1.5,
            )

    def test_missing_column_raises_error(self):
        invalid_data = self.data.drop(columns=["signal"])

        with self.assertRaises(ValueError):
            backtest_strategy(invalid_data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
