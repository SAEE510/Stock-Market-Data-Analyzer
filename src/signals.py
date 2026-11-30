
"""Generate educational trading signals from technical indicators."""

import pandas as pd

from src.indicators import (
    calculate_sma,
    calculate_ema,
    calculate_rsi,
)


def generate_trading_signals(
    data,
    short_period=20,
    long_period=50,
    rsi_period=14,
):
    """
    Generate BUY, SELL, and HOLD signals.

    BUY:
        Short SMA crosses above long SMA and RSI is below 70.

    SELL:
        Short SMA crosses below long SMA and RSI is above 30.

    HOLD:
        No qualifying crossover occurs.

    Signals are educational and are not financial advice.
    """

    if data is None or data.empty:
        raise ValueError("Input stock data is empty.")

    if short_period <= 0 or long_period <= 0 or rsi_period <= 0:
        raise ValueError("Indicator periods must be greater than zero.")

    if short_period >= long_period:
        raise ValueError("Short period must be smaller than long period.")

    required_columns = {"close"}

    if not required_columns.issubset(data.columns):
        raise ValueError("Input data must contain a 'close' column.")

    df = data.copy()

    # Calculate indicators.
    df = calculate_sma(df, period=short_period)
    df = df.rename(columns={"sma": "short_sma"})

    df = calculate_sma(df, period=long_period)
    df = df.rename(columns={"sma": "long_sma"})

    df = calculate_ema(df, period=short_period)
    df = df.rename(columns={"ema": "ema"})

    df = calculate_rsi(df, period=rsi_period)

    # Previous day's moving averages.
    previous_short = df["short_sma"].shift(1)
    previous_long = df["long_sma"].shift(1)

    # Detect moving average crossovers.
    bullish_crossover = (
        (previous_short <= previous_long)
        & (df["short_sma"] > df["long_sma"])
    )

    bearish_crossover = (
        (previous_short >= previous_long)
        & (df["short_sma"] < df["long_sma"])
    )

    # Default signal.
    df["signal"] = "HOLD"

    # Apply BUY condition.
    buy_condition = bullish_crossover & (df["rsi"] < 70)
    df.loc[buy_condition, "signal"] = "BUY"

    # Apply SELL condition.
    sell_condition = bearish_crossover & (df["rsi"] > 30)
    df.loc[sell_condition, "signal"] = "SELL"

    return df
