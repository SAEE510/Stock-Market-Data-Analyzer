
"""Tests for portfolio database operations."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from db.database import initialize_database
from db.operations import add_stock
from db.portfolio_operations import (
    create_portfolio,
    get_portfolio,
    get_portfolio_transactions,
    add_portfolio_transaction,
)


class TestPortfolioOperations(unittest.TestCase):

    def setUp(self):
        """Create an isolated temporary database for each test."""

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
            "Test Portfolio",
            100000,
        )

    def tearDown(self):
        """Restore the original database path and remove test database."""

        self.db_patcher.stop()
        self.temp_dir.cleanup()

    def test_create_portfolio(self):

        portfolio = get_portfolio(self.portfolio_id)

        self.assertEqual(portfolio["name"], "Test Portfolio")
        self.assertEqual(portfolio["initial_cash"], 100000)
        self.assertEqual(portfolio["currency"], "INR")

    def test_empty_portfolio_name_rejected(self):

        with self.assertRaises(ValueError):
            create_portfolio("", 100000)

    def test_negative_initial_cash_rejected(self):

        with self.assertRaises(ValueError):
            create_portfolio("Invalid Portfolio", -1000)

    def test_buy_transaction(self):

        transaction_id = add_portfolio_transaction(
            portfolio_id=self.portfolio_id,
            symbol="RELIANCE.NS",
            transaction_type="BUY",
            quantity=5,
            price=1000,
            transaction_date="2026-11-30",
            transaction_cost=10,
        )

        transactions = get_portfolio_transactions(
            self.portfolio_id
        )

        self.assertGreater(transaction_id, 0)
        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0]["transaction_type"], "BUY")
        self.assertEqual(transactions[0]["quantity"], 5)

    def test_buy_and_sell_transactions(self):

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "BUY",
            5,
            1000,
            "2026-11-28",
            10,
        )

        add_portfolio_transaction(
            self.portfolio_id,
            "RELIANCE.NS",
            "SELL",
            2,
            1100,
            "2026-11-30",
            5,
        )

        transactions = get_portfolio_transactions(
            self.portfolio_id
        )

        self.assertEqual(len(transactions), 2)
        self.assertEqual(transactions[1]["transaction_type"], "SELL")
        self.assertEqual(transactions[1]["quantity"], 2)

    def test_insufficient_cash_rejected(self):

        small_portfolio = create_portfolio(
            "Small Portfolio",
            1000,
        )

        with self.assertRaisesRegex(ValueError, "Insufficient portfolio cash"):

            add_portfolio_transaction(
                small_portfolio,
                "RELIANCE.NS",
                "BUY",
                2,
                1000,
                "2026-11-30",
            )

        transactions = get_portfolio_transactions(small_portfolio)

        self.assertEqual(len(transactions), 0)

    def test_insufficient_shares_rejected(self):

        with self.assertRaisesRegex(ValueError, "Insufficient shares"):

            add_portfolio_transaction(
                self.portfolio_id,
                "RELIANCE.NS",
                "SELL",
                1,
                1000,
                "2026-11-30",
            )

    def test_invalid_transaction_type_rejected(self):

        with self.assertRaises(ValueError):

            add_portfolio_transaction(
                self.portfolio_id,
                "RELIANCE.NS",
                "INVALID",
                1,
                1000,
                "2026-11-30",
            )


if __name__ == "__main__":
    unittest.main()
