
"""Technical indicators for stock market analysis."""

import pandas as pd


def calculate_sma(data, period=20):
    """
    Calculate the Simple Moving Average (SMA).

    Parameters:
        data: DataFrame containing a close column.
        period: Number of periods for the moving average.

    Returns:
        DataFrame with an additional SMA column.
    """

    if data is None or data.empty:
        raise ValueError("Input stock data is empty.")

    if "close" not in data.columns:
        raise ValueError("Input data must contain a 'close' column.")

    if period <= 0:
        raise ValueError("Period must be greater than zero.")

    df = data.copy()

    df["sma"] = df["close"].rolling(
        window=period,
        min_periods=period,
    ).mean()

    return df


def calculate_ema(data, period=20):
    """
    Calculate the Exponential Moving Average (EMA).

    Recent prices receive greater weight than older prices.
    """

    if data is None or data.empty:
        raise ValueError("Input stock data is empty.")

    if "close" not in data.columns:
        raise ValueError("Input data must contain a 'close' column.")

    if period <= 0:
        raise ValueError("Period must be greater than zero.")

    df = data.copy()

    df["ema"] = df["close"].ewm(
        span=period,
        adjust=False,
        min_periods=period,
    ).mean()

    return df


def calculate_rsi(data, period=14):
    """
    Calculate the Relative Strength Index (RSI).

    RSI values range from 0 to 100.
    """

    if data is None or data.empty:
        raise ValueError("Input stock data is empty.")

    if "close" not in data.columns:
        raise ValueError("Input data must contain a 'close' column.")

    if period <= 0:
        raise ValueError("Period must be greater than zero.")

    df = data.copy()

    # Calculate daily price changes.
    delta = df["close"].diff()

    # Separate upward and downward movements.
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # Calculate average gains and losses.
    average_gain = gain.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False,
    ).mean()

    average_loss = loss.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False,
    ).mean()

    # Calculate Relative Strength.
    rs = average_gain / average_loss

    # Calculate RSI.
    df["rsi"] = 100 - (100 / (1 + rs))

    # Handle periods with no losses.
    df.loc[
        (average_loss == 0) & (average_gain > 0),
        "rsi",
    ] = 100

    # Handle periods with neither gains nor losses.
    df.loc[
        (average_gain == 0) & (average_loss == 0),
        "rsi",
    ] = 50

    return df
