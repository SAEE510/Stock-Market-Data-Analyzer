
"""Generate and store stock trading signal alerts."""

from db.database import get_connection
from src.analysis import analyze_stock


def check_stock_alert(symbol):
    """
    Analyze a stock and save its latest BUY or SELL signal.

    Duplicate alerts for the same symbol, type, and date
    are ignored.
    """

    symbol = symbol.strip().upper()

    if not symbol:
        raise ValueError("Stock symbol cannot be empty.")

    # Reuse the existing stock analysis engine.
    analysis = analyze_stock(symbol)

    if analysis.empty:
        return {
            "symbol": symbol,
            "status": "no_data",
            "message": "No analysis data available.",
        }

    # Examine the latest available trading record.
    latest = analysis.iloc[-1]

    signal = str(latest["signal"]).upper()

    # HOLD signals do not generate alerts.
    if signal not in ("BUY", "SELL"):
        return {
            "symbol": symbol,
            "status": "no_alert",
            "signal": signal,
            "message": "No new BUY or SELL signal.",
        }

    signal_date = str(latest["trade_date"])[:10]
    trigger_price = float(latest["close"])

    message = (
        f"{signal} signal detected for {symbol} "
        f"at closing price {trigger_price:.2f} "
        f"on {signal_date}."
    )

    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO alerts (
                symbol,
                alert_type,
                signal_date,
                trigger_price,
                message
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                symbol,
                signal,
                signal_date,
                trigger_price,
                message,
            ),
        )

        conn.commit()

        if cursor.rowcount == 1:
            return {
                "symbol": symbol,
                "status": "created",
                "alert_type": signal,
                "signal_date": signal_date,
                "trigger_price": trigger_price,
                "message": message,
            }

        return {
            "symbol": symbol,
            "status": "duplicate",
            "alert_type": signal,
            "signal_date": signal_date,
            "message": "This alert has already been recorded.",
        }

    finally:
        conn.close()


def check_all_stock_alerts():
    """Check all registered stocks for their latest signals."""

    conn = get_connection()

    try:
        rows = conn.execute(
            "SELECT symbol FROM stocks ORDER BY symbol"
        ).fetchall()

        symbols = [row[0] for row in rows]

    finally:
        conn.close()

    results = []

    for symbol in symbols:
        result = check_stock_alert(symbol)
        results.append(result)

    return {
        "stocks_checked": len(symbols),
        "alerts_created": sum(
            result["status"] == "created"
            for result in results
        ),
        "results": results,
    }
