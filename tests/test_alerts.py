
"""Tests for the stock alert engine."""

import sqlite3
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src.alerts import check_stock_alert


class TestAlerts(unittest.TestCase):

    def setUp(self):
        """Create an isolated temporary database for each test."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_alerts.db"

        conn = sqlite3.connect(self.db_path)

        conn.execute("""
            CREATE TABLE stocks (
                symbol TEXT PRIMARY KEY
            )
        """)

        conn.execute("""
            CREATE TABLE alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                alert_type TEXT NOT NULL
                    CHECK (alert_type IN ('BUY', 'SELL')),
                signal_date TEXT NOT NULL,
                trigger_price REAL NOT NULL CHECK (trigger_price > 0),
                message TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (symbol)
                    REFERENCES stocks(symbol)
                    ON DELETE CASCADE,
                UNIQUE (symbol, alert_type, signal_date)
            )
        """)

        conn.execute(
            "INSERT INTO stocks (symbol) VALUES (?)",
            ("TEST.NS",),
        )

        conn.commit()
        conn.close()

        self.database_patch = patch(
            "src.alerts.get_connection",
            side_effect=self.get_test_connection,
        )

        self.analysis_patch = patch("src.alerts.analyze_stock")

        self.database_patch.start()
        self.mock_analysis = self.analysis_patch.start()

    def get_test_connection(self):
        """Return a connection to the temporary database."""

        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def make_analysis(self, signal="BUY"):
        """Create sample analysis output."""

        return pd.DataFrame([
            {
                "trade_date": "2026-11-30",
                "close": 1500.0,
                "signal": signal,
            }
        ])

    def tearDown(self):
        """Restore patches and remove temporary database."""

        self.analysis_patch.stop()
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def test_buy_alert_created(self):
        """A BUY signal should create an alert."""

        self.mock_analysis.return_value = self.make_analysis("BUY")

        result = check_stock_alert("TEST.NS")

        self.assertEqual(result["status"], "created")
        self.assertEqual(result["alert_type"], "BUY")
        self.assertEqual(result["trigger_price"], 1500.0)

    def test_sell_alert_created(self):
        """A SELL signal should create an alert."""

        self.mock_analysis.return_value = self.make_analysis("SELL")

        result = check_stock_alert("TEST.NS")

        self.assertEqual(result["status"], "created")
        self.assertEqual(result["alert_type"], "SELL")

    def test_duplicate_alert_prevented(self):
        """The same signal should not be stored twice."""

        self.mock_analysis.return_value = self.make_analysis("BUY")

        first_result = check_stock_alert("TEST.NS")
        second_result = check_stock_alert("TEST.NS")

        self.assertEqual(first_result["status"], "created")
        self.assertEqual(second_result["status"], "duplicate")

        conn = self.get_test_connection()

        try:
            count = conn.execute(
                "SELECT COUNT(*) FROM alerts"
            ).fetchone()[0]
        finally:
            conn.close()

        self.assertEqual(count, 1)

    def test_hold_signal_does_not_create_alert(self):
        """A HOLD signal should not create a database record."""

        self.mock_analysis.return_value = self.make_analysis("HOLD")

        result = check_stock_alert("TEST.NS")

        self.assertEqual(result["status"], "no_alert")

        conn = self.get_test_connection()

        try:
            count = conn.execute(
                "SELECT COUNT(*) FROM alerts"
            ).fetchone()[0]
        finally:
            conn.close()

        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()
