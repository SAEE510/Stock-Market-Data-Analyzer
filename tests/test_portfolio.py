
"""Tests for portfolio accounting calculations."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from db.database import initialize_database
from db.operations import add_stock, save_historical_prices
from db.portfolio_operations import (
    create_portfolio,
    add_portfolio_transaction,
)
from src.portfolio import calculate_portfolio_summary


class TestPortfolioAccounting(unittest.TestCase):

    def setUp(self):
        """Create an isolated database for each test."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        self.db_patcher = patch("db.database.DB_PATH", self.db_path)
        self.db_patcher.start()

        initialize_database()

        add_stock(
            "RELIANCE.NS",
            company_name="Reliance Industries Limited",
            exchange="NSE",
        )

        self.portfolio_id = create_portfolio(
            "Accounting Test Portfolio",
            20000,
        )

    def tearDown(self):
        self.db_patcher.stop()
        self.temp_dir.cleanup()

    def test_empty_portfolio_summary(self):

        result = calculate_portfolio_summary(
            self.portfolio_id
        )

        self.assertEqual(result["available_cash"], 20000)
        self.assertEqual(result["total_market_value"], 0)
        self.assertEqual(result["total_portfolio_value"], 20000)
        self.assertEqual(result["total_profit_loss"], 0)
        self.assertTrue(result["holdings"].empty)

    def test_weighted_average_cost(self):

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            5,
            1000,
            "2026-11-25",
            10,
        )

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            5,
            1200,
            "2026-11-26",
            10,
        )

        result = calculate_portfolio_summary(
            self.portfolio_id,
            {"RELIANCE.NS": 1300},
        )

        holding = result["holdings"].iloc[0]

        self.assertEqual(holding["quantity"], 10)
        self.assertAlmostEqual(holding["average_cost"], 1102)
        self.assertAlmostEqual(result["available_cash"], 8980)

    def test_realized_profit_loss(self):

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            10,
            1000,
            "2026-11-25",
        )

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "SELL",
            4,
            1200,
            "2026-11-26",
        )

        result = calculate_portfolio_summary(
            self.portfolio_id,
            {"RELIANCE.NS": 1100},
        )

        self.assertAlmostEqual(
            result["realized_profit_loss"],
            800,
        )

        self.assertEqual(
            result["holdings"].iloc[0]["quantity"],
            6,
        )

    def test_unrealized_profit_loss(self):

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            5,
            1000,
            "2026-11-25",
        )

        result = calculate_portfolio_summary(
            self.portfolio_id,
            {"RELIANCE.NS": 1200},
        )

        self.assertAlmostEqual(
            result["unrealized_profit_loss"],
            1000,
        )

        self.assertAlmostEqual(
            result["total_market_value"],
            6000,
        )

    def test_complete_portfolio_valuation(self):

        # Buy 5 shares at 1000 with a cost of 10.
        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            5,
            1000,
            "2026-11-25",
            10,
        )

        # Buy another 5 shares at 1200 with a cost of 10.
        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            5,
            1200,
            "2026-11-26",
            10,
        )

        # Sell 4 shares at 1300 with a cost of 5.
        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "SELL",
            4,
            1300,
            "2026-11-27",
            5,
        )

        result = calculate_portfolio_summary(
            self.portfolio_id,
            {"RELIANCE.NS": 1400},
        )

        self.assertAlmostEqual(result["available_cash"], 14175)
        self.assertAlmostEqual(result["total_cost_basis"], 6612)
        self.assertAlmostEqual(result["total_market_value"], 8400)
        self.assertAlmostEqual(result["total_portfolio_value"], 22575)
        self.assertAlmostEqual(result["realized_profit_loss"], 787)
        self.assertAlmostEqual(result["unrealized_profit_loss"], 1788)
        self.assertAlmostEqual(result["total_profit_loss"], 2575)

    def test_latest_database_price_is_used(self):

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            2,
            1000,
            "2026-11-25",
        )

        save_historical_prices([
            {
                "symbol": "RELIANCE.NS",
                "trade_date": "2026-11-30",
                "open": 1390,
                "high": 1420,
                "low": 1380,
                "close": 1400,
                "volume": 100000,
                "source": "test",
            }
        ])

        result = calculate_portfolio_summary(
            self.portfolio_id
        )

        self.assertAlmostEqual(
            result["holdings"].iloc[0]["current_price"],
            1400,
        )

    def test_missing_portfolio_raises_error(self):

        with self.assertRaisesRegex(ValueError, "Portfolio does not exist"):

            calculate_portfolio_summary(99999)

    def test_invalid_current_price_raises_error(self):

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            2,
            1000,
            "2026-11-25",
        )

        with self.assertRaisesRegex(ValueError, "Invalid current price"):

            calculate_portfolio_summary(
                self.portfolio_id,
                {"RELIANCE.NS": -100},
            )


if __name__ == "__main__":
    unittest.main()
