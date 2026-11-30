
"""API endpoint tests using an isolated temporary SQLite database."""

import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app
from db.database import SCHEMA_PATH


class TestAPI(unittest.TestCase):

    def setUp(self):
        """Create a temporary database and redirect API connections."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_api.db"

        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")

        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
            connection.executescript(schema_file.read())

        # Insert a stock and historical prices for API tests.
        connection.execute(
            """
            INSERT INTO stocks (symbol, company_name, exchange, currency)
            VALUES (?, ?, ?, ?)
            """,
            ("RELIANCE.NS", "Reliance Industries", "NSE", "INR"),
        )

        connection.executemany(
            """
            INSERT INTO historical_prices (
                symbol, trade_date, open, high, low,
                close, adj_close, volume, source
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    "RELIANCE.NS",
                    f"2026-01-{day:02d}",
                    1400 + day,
                    1450 + day,
                    1390 + day,
                    1420 + day,
                    1420 + day,
                    100000,
                    "test",
                )
                for day in range(1, 16)
            ],
        )

        connection.commit()
        connection.close()

        # Redirect all database connections to the temporary database.
        self.database_patches = [
            patch(
                "db.database.get_connection",
                side_effect=self.get_test_connection,
            ),
            patch(
                "db.operations.get_connection",
                side_effect=self.get_test_connection,
            ),
            patch(
                "api.main.get_connection",
                side_effect=self.get_test_connection,
            ),
        ]

        for database_patch in self.database_patches:
            database_patch.start()

        self.client = TestClient(app)

    def tearDown(self):
        """Restore database connections and remove temporary files."""

        self.client.close()

        for database_patch in reversed(self.database_patches):
            database_patch.stop()

        self.temp_dir.cleanup()

    def get_test_connection(self):
        """Return a connection to the temporary test database."""

        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_test_portfolio(self, name="API Test Portfolio"):
        """Create a portfolio for endpoint tests."""

        response = self.client.post(
            "/portfolios",
            json={
                "name": name,
                "initial_cash": 100000,
                "currency": "INR",
            },
        )

        self.assertEqual(response.status_code, 201)
        return response.json()["portfolio_id"]

    # -------------------------
    # Basic API tests
    # -------------------------

    def test_root_endpoint(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "running")

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")

    # -------------------------
    # Stock API tests
    # -------------------------

    def test_list_stocks(self):
        response = self.client.get("/stocks")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(
            response.json()["stocks"][0]["symbol"],
            "RELIANCE.NS",
        )

    def test_get_existing_stock(self):
        response = self.client.get("/stocks/RELIANCE.NS")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["symbol"], "RELIANCE.NS")

    def test_get_missing_stock(self):
        response = self.client.get("/stocks/UNKNOWN.NS")

        self.assertEqual(response.status_code, 404)

    def test_stock_analysis(self):
        response = self.client.get(
            "/stocks/RELIANCE.NS/analysis"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["symbol"], "RELIANCE.NS")
        self.assertEqual(response.json()["count"], 15)

    def test_stock_analysis_invalid_period(self):
        response = self.client.get(
            "/stocks/RELIANCE.NS/analysis?short_period=0"
        )

        self.assertEqual(response.status_code, 422)

    # -------------------------
    # Portfolio API tests
    # -------------------------

    def test_create_portfolio(self):
        response = self.client.post(
            "/portfolios",
            json={
                "name": "Test Portfolio",
                "initial_cash": 100000,
                "currency": "INR",
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("portfolio_id", response.json())

    def test_duplicate_portfolio_name(self):
        self.create_test_portfolio("Duplicate Portfolio")

        response = self.client.post(
            "/portfolios",
            json={
                "name": "Duplicate Portfolio",
                "initial_cash": 50000,
                "currency": "INR",
            },
        )

        self.assertEqual(response.status_code, 409)

    def test_invalid_portfolio_request(self):
        response = self.client.post(
            "/portfolios",
            json={
                "name": "",
                "initial_cash": -100,
                "currency": "INR",
            },
        )

        self.assertEqual(response.status_code, 422)

    def test_get_portfolio_summary(self):
        portfolio_id = self.create_test_portfolio()

        response = self.client.get(
            f"/portfolios/{portfolio_id}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["available_cash"], 100000)
        self.assertEqual(response.json()["holdings"], [])

    def test_missing_portfolio(self):
        response = self.client.get("/portfolios/9999")

        self.assertEqual(response.status_code, 404)

    def test_list_empty_transactions(self):
        portfolio_id = self.create_test_portfolio()

        response = self.client.get(
            f"/portfolios/{portfolio_id}/transactions"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)

    # -------------------------
    # Transaction API tests
    # -------------------------

    def test_buy_and_sell_transactions(self):
        portfolio_id = self.create_test_portfolio()

        buy = self.client.post(
            f"/portfolios/{portfolio_id}/transactions",
            json={
                "symbol": "RELIANCE.NS",
                "transaction_type": "BUY",
                "quantity": 10,
                "price": 1300,
                "transaction_date": "2026-01-01",
                "transaction_cost": 13,
            },
        )

        self.assertEqual(buy.status_code, 201)

        sell = self.client.post(
            f"/portfolios/{portfolio_id}/transactions",
            json={
                "symbol": "RELIANCE.NS",
                "transaction_type": "SELL",
                "quantity": 4,
                "price": 1350,
                "transaction_date": "2026-01-02",
                "transaction_cost": 5.40,
            },
        )

        self.assertEqual(sell.status_code, 201)

        summary = self.client.get(
            f"/portfolios/{portfolio_id}"
        ).json()

        self.assertEqual(summary["holdings"][0]["quantity"], 6)
        self.assertAlmostEqual(
            summary["available_cash"],
            92381.60,
        )
        self.assertAlmostEqual(
            summary["realized_profit_loss"],
            189.40,
        )

    def test_insufficient_cash_rejected(self):
        portfolio_id = self.create_test_portfolio()

        response = self.client.post(
            f"/portfolios/{portfolio_id}/transactions",
            json={
                "symbol": "RELIANCE.NS",
                "transaction_type": "BUY",
                "quantity": 100,
                "price": 2000,
                "transaction_date": "2026-01-01",
                "transaction_cost": 0,
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Insufficient", response.json()["detail"])

    def test_overselling_rejected(self):
        portfolio_id = self.create_test_portfolio()

        self.client.post(
            f"/portfolios/{portfolio_id}/transactions",
            json={
                "symbol": "RELIANCE.NS",
                "transaction_type": "BUY",
                "quantity": 5,
                "price": 1000,
                "transaction_date": "2026-01-01",
                "transaction_cost": 0,
            },
        )

        response = self.client.post(
            f"/portfolios/{portfolio_id}/transactions",
            json={
                "symbol": "RELIANCE.NS",
                "transaction_type": "SELL",
                "quantity": 6,
                "price": 1100,
                "transaction_date": "2026-01-02",
                "transaction_cost": 0,
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Insufficient", response.json()["detail"])

    def test_unknown_stock_transaction_rejected(self):
        portfolio_id = self.create_test_portfolio()

        response = self.client.post(
            f"/portfolios/{portfolio_id}/transactions",
            json={
                "symbol": "UNKNOWN.NS",
                "transaction_type": "BUY",
                "quantity": 1,
                "price": 100,
                "transaction_date": "2026-01-01",
                "transaction_cost": 0,
            },
        )

        self.assertEqual(response.status_code, 404)

    def test_missing_portfolio_transaction_rejected(self):
        response = self.client.post(
            "/portfolios/9999/transactions",
            json={
                "symbol": "RELIANCE.NS",
                "transaction_type": "BUY",
                "quantity": 1,
                "price": 100,
                "transaction_date": "2026-01-01",
            },
        )

        self.assertEqual(response.status_code, 404)

    def test_transaction_history(self):
        portfolio_id = self.create_test_portfolio()

        self.client.post(
            f"/portfolios/{portfolio_id}/transactions",
            json={
                "symbol": "RELIANCE.NS",
                "transaction_type": "BUY",
                "quantity": 2,
                "price": 1000,
                "transaction_date": "2026-01-01",
            },
        )

        response = self.client.get(
            f"/portfolios/{portfolio_id}/transactions"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(
            response.json()["transactions"][0]["transaction_type"],
            "BUY",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
