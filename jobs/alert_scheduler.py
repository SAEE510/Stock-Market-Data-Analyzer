
"""Schedule automatic stock data refresh and signal alerts."""

import logging
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from db.database import get_connection
from src.ingestion import ingest_from_yahoo
from src.alerts import check_stock_alert


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

IST = ZoneInfo("Asia/Kolkata")


def refresh_and_check_all_stocks():
    """Refresh market data and check alerts for every registered stock."""

    conn = get_connection()

    try:
        rows = conn.execute(
            "SELECT symbol FROM stocks ORDER BY symbol"
        ).fetchall()

        symbols = [row[0] for row in rows]

    finally:
        conn.close()

    # Download a rolling 14-day window.
    end_date = (date.today() + timedelta(days=1)).isoformat()
    start_date = (date.today() - timedelta(days=14)).isoformat()

    results = []

    for symbol in symbols:
        try:
            # Refresh existing stock data.
            ingestion_result = ingest_from_yahoo(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
            )

            logger.info(
                "%s: refreshed %s records.",
                symbol,
                ingestion_result["records_saved"],
            )

            # Analyze the refreshed database data.
            alert_result = check_stock_alert(symbol)

            results.append({
                "symbol": symbol,
                "status": "success",
                "records_saved": ingestion_result["records_saved"],
                "alert": alert_result,
            })

        except Exception as error:
            logger.exception(
                "Could not refresh or analyze %s.",
                symbol,
            )

            results.append({
                "symbol": symbol,
                "status": "failed",
                "error": str(error),
            })

    return {
        "stocks_checked": len(symbols),
        "successful": sum(
            result["status"] == "success"
            for result in results
        ),
        "failed": sum(
            result["status"] == "failed"
            for result in results
        ),
        "alerts_created": sum(
            result.get("alert", {}).get("status") == "created"
            for result in results
        ),
        "results": results,
    }


def run_alert_check():
    """Run the complete data refresh and alert workflow."""

    logger.info("Starting scheduled stock refresh and alert check.")

    try:
        results = refresh_and_check_all_stocks()

        logger.info(
            "Stocks: %s | Successful: %s | Failed: %s | Alerts: %s",
            results["stocks_checked"],
            results["successful"],
            results["failed"],
            results["alerts_created"],
        )

        for result in results["results"]:
            logger.info(
                "%s: %s",
                result["symbol"],
                result["status"],
            )

        logger.info("Scheduled stock check completed.")

        return results

    except Exception:
        logger.exception("Scheduled stock check failed.")
        return None


def start_scheduler():
    """Start weekday stock automation at 6 PM IST."""

    scheduler = BlockingScheduler(timezone=IST)

    trigger = CronTrigger(
        day_of_week="mon-fri",
        hour=18,
        minute=0,
        timezone=IST,
    )

    scheduler.add_job(
        run_alert_check,
        trigger=trigger,
        id="daily_stock_alert_check",
        name="Daily Stock Refresh and Alert Check",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    logger.info("Stock automation scheduler started.")
    logger.info("Schedule: Monday-Friday at 6:00 PM IST.")
    logger.info("Press Ctrl+C to stop.")

    try:
        scheduler.start()
    except KeyboardInterrupt:
        logger.info("Stopping stock automation scheduler.")
        scheduler.shutdown()


if __name__ == "__main__":
    start_scheduler()
