
"""Tests for the automated stock refresh and alert scheduler."""

import unittest
from unittest.mock import MagicMock, patch

from jobs.alert_scheduler import refresh_and_check_all_stocks


class TestAlertScheduler(unittest.TestCase):

    @patch("jobs.alert_scheduler.check_stock_alert")
    @patch("jobs.alert_scheduler.ingest_from_yahoo")
    @patch("jobs.alert_scheduler.get_connection")
    def test_successful_refresh_and_alert(
        self, mock_connection, mock_ingestion, mock_alert
    ):
        connection = MagicMock()
        mock_connection.return_value = connection
        connection.execute.return_value.fetchall.return_value = [
            ("RELIANCE.NS",),
            ("TCS.NS",),
        ]

        mock_ingestion.return_value = {"records_saved": 10}
        mock_alert.return_value = {"status": "created"}

        result = refresh_and_check_all_stocks()

        self.assertEqual(result["stocks_checked"], 2)
        self.assertEqual(result["successful"], 2)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["alerts_created"], 2)

        self.assertEqual(mock_ingestion.call_count, 2)
        self.assertEqual(mock_alert.call_count, 2)
        connection.close.assert_called_once()

    @patch("jobs.alert_scheduler.check_stock_alert")
    @patch("jobs.alert_scheduler.ingest_from_yahoo")
    @patch("jobs.alert_scheduler.get_connection")
    def test_one_stock_failure_does_not_stop_others(
        self, mock_connection, mock_ingestion, mock_alert
    ):
        connection = MagicMock()
        mock_connection.return_value = connection
        connection.execute.return_value.fetchall.return_value = [
            ("RELIANCE.NS",),
            ("TCS.NS",),
        ]

        mock_ingestion.side_effect = [
            RuntimeError("Yahoo Finance unavailable"),
            {"records_saved": 5},
        ]

        mock_alert.return_value = {"status": "no_alert"}

        result = refresh_and_check_all_stocks()

        self.assertEqual(result["stocks_checked"], 2)
        self.assertEqual(result["successful"], 1)
        self.assertEqual(result["failed"], 1)

        self.assertEqual(mock_ingestion.call_count, 2)
        mock_alert.assert_called_once_with("TCS.NS")

    @patch("jobs.alert_scheduler.check_stock_alert")
    @patch("jobs.alert_scheduler.ingest_from_yahoo")
    @patch("jobs.alert_scheduler.get_connection")
    def test_no_registered_stocks(
        self, mock_connection, mock_ingestion, mock_alert
    ):
        connection = MagicMock()
        mock_connection.return_value = connection
        connection.execute.return_value.fetchall.return_value = []

        result = refresh_and_check_all_stocks()

        self.assertEqual(result["stocks_checked"], 0)
        self.assertEqual(result["successful"], 0)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["alerts_created"], 0)

        mock_ingestion.assert_not_called()
        mock_alert.assert_not_called()


if __name__ == "__main__":
    unittest.main()
