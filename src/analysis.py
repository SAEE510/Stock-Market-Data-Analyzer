
"""Analyze stored stock prices using technical indicators and signals."""

import pandas as pd

from db.operations import get_historical_prices
from src.signals import generate_trading_signals


def analyze_stock(
    symbol,
    start_date=None,
    end_date=None,
    short_period=20,
    long_period=50,
    rsi_period=14,
):
    """Retrieve stored prices and calculate technical indicators."""

    symbol = symbol.strip().upper()

    if not symbol:
        raise ValueError("Stock symbol cannot be empty.")

    # Retrieve historical prices from SQLite.
    records = get_historical_prices(
        symbol,
        start_date=start_date,
        end_date=end_date,
    )

    if not records:
        raise ValueError(
            f"No historical price records found for {symbol}."
        )

    # Convert database records into a DataFrame.
    data = pd.DataFrame(records)

    # Generate indicators and trading signals.
    result = generate_trading_signals(
        data,
        short_period=short_period,
        long_period=long_period,
        rsi_period=rsi_period,
    )

    return result
