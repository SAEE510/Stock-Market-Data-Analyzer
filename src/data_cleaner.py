
"""Data cleaning and validation for stock market data."""

import pandas as pd


REQUIRED_COLUMNS = [
    "symbol",
    "trade_date",
    "open",
    "high",
    "low",
    "close",
    "volume",
]

OPTIONAL_COLUMNS = [
    "adj_close",
    "source",
]


def clean_stock_data(data):
    """
    Clean and validate stock market data.

    Accepts a Pandas DataFrame and returns a cleaned DataFrame.
    Invalid rows are removed.
    """

    if data is None or data.empty:
        raise ValueError("Input stock data is empty.")

    df = data.copy()

    # Standardize column names
    df.columns = [str(column).strip().lower() for column in df.columns]

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Add optional columns when missing
    if "adj_close" not in df.columns:
        df["adj_close"] = None

    if "source" not in df.columns:
        df["source"] = "csv"

    # Standardize stock symbols
    df["symbol"] = df["symbol"].astype("string").str.strip().str.upper()

    # Convert dates
    df["trade_date"] = pd.to_datetime(
        df["trade_date"],
        errors="coerce",
    )

    # Convert numeric columns
    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Remove rows with missing required values
    df = df.dropna(
        subset=REQUIRED_COLUMNS
    )

    # Remove invalid symbols
    df = df[df["symbol"].str.len() > 0]

    # Remove invalid prices and volumes
    df = df[
        (df["open"] > 0)
        & (df["high"] > 0)
        & (df["low"] > 0)
        & (df["close"] > 0)
        & (df["volume"] >= 0)
    ]

    # Validate high and low price relationships
    df = df[
        (df["high"] >= df["low"])
        & (df["high"] >= df["open"])
        & (df["high"] >= df["close"])
        & (df["low"] <= df["open"])
        & (df["low"] <= df["close"])
    ]

    # Adjusted close must be positive when provided
    df = df[
        df["adj_close"].isna()
        | (df["adj_close"] > 0)
    ]

    # Remove duplicate stock/date records
    df = df.drop_duplicates(
        subset=["symbol", "trade_date"],
        keep="last",
    )

    # Sort records
    df = df.sort_values(
        by=["symbol", "trade_date"]
    ).reset_index(drop=True)

    # Store dates in YYYY-MM-DD format
    df["trade_date"] = df["trade_date"].dt.strftime("%Y-%m-%d")

    return df[
        [
            "symbol",
            "trade_date",
            "open",
            "high",
            "low",
            "close",
            "adj_close",
            "volume",
            "source",
        ]
    ]


def load_csv_data(file_path):
    """Read a CSV file and return cleaned stock data."""

    data = pd.read_csv(file_path)

    return clean_stock_data(data)
