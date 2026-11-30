
"""Download historical stock data from Yahoo Finance."""

import pandas as pd
import yfinance as yf

from src.data_cleaner import clean_stock_data


def download_stock_data(symbol, start_date, end_date):
    """
    Download historical stock data from Yahoo Finance.

    Parameters:
        symbol: Yahoo Finance ticker, e.g. RELIANCE.NS
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format

    Returns:
        Cleaned Pandas DataFrame.
    """

    symbol = symbol.strip().upper()

    if not symbol:
        raise ValueError("Stock symbol cannot be empty.")

    if pd.Timestamp(start_date) >= pd.Timestamp(end_date):
        raise ValueError("Start date must be earlier than end date.")

    try:
        data = yf.download(
            symbol,
            start=start_date,
            end=end_date,
            interval="1d",
            auto_adjust=False,
            progress=False,
            threads=False,
        )
    except Exception as error:
        raise RuntimeError(
            f"Failed to download data for {symbol}: {error}"
        ) from error

    if data is None or data.empty:
        raise ValueError(
            f"No historical data found for {symbol}. "
            "Check the symbol, dates, or internet connection."
        )

    # Handle MultiIndex columns returned by some yfinance versions
    if isinstance(data.columns, pd.MultiIndex):
        if symbol in data.columns.get_level_values(0):
            data.columns = data.columns.get_level_values(1)
        else:
            data.columns = data.columns.get_level_values(0)

    # Standardize Yahoo Finance column names
    data = data.reset_index()

    data.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in data.columns
    ]

    # Yahoo Finance normally names the date column "date"
    if "datetime" in data.columns and "date" not in data.columns:
        data = data.rename(columns={"datetime": "date"})

    if "date" not in data.columns:
        raise ValueError("Yahoo Finance response does not contain a date column.")

    data = data.rename(columns={"date": "trade_date"})

    # Add stock symbol and source
    data["symbol"] = symbol
    data["source"] = "yfinance"

    # Ensure optional adjusted close exists
    if "adj_close" not in data.columns:
        data["adj_close"] = None

    # Clean and validate downloaded data
    return clean_stock_data(data)


if __name__ == "__main__":
    df = download_stock_data(
        symbol="RELIANCE.NS",
        start_date="2026-11-01",
        end_date="2026-11-30",
    )

    print(df.to_string(index=False))
    print("\nTotal records:", len(df))
