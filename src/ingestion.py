
"""Coordinate stock data loading and SQLite storage."""

from src.data_cleaner import load_csv_data
from src.data_loader import download_stock_data

from db.operations import add_stock, save_historical_prices


def _save_dataframe(data):
    """Register stocks and save their historical price records."""

    if data.empty:
        return 0

    # Register every unique stock before saving its prices.
    symbols = data["symbol"].unique()

    for symbol in symbols:
        add_stock(symbol)

    # Convert the DataFrame into a list of dictionaries.
    records = data.to_dict(orient="records")

    # Save all historical price records.
    return save_historical_prices(records)


def ingest_from_yahoo(
    symbol,
    start_date,
    end_date,
    company_name=None,
    exchange=None,
    currency="INR",
):
    """Download stock data from Yahoo Finance and save it to SQLite."""

    symbol = symbol.strip().upper()

    # Download and clean stock data.
    data = download_stock_data(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
    )

    # Register the stock with its metadata.
    add_stock(
        symbol,
        company_name=company_name,
        exchange=exchange,
        currency=currency,
    )

    # Save historical prices.
    records_saved = save_historical_prices(
        data.to_dict(orient="records")
    )

    return {
        "symbol": symbol,
        "source": "yfinance",
        "records_saved": records_saved,
    }


def ingest_from_csv(file_path):
    """Load stock data from a CSV file and save it to SQLite."""

    # Read and clean the CSV file.
    data = load_csv_data(file_path)

    # Save stocks and their historical prices.
    records_saved = _save_dataframe(data)

    return {
        "symbols": sorted(data["symbol"].unique().tolist()),
        "source": "csv",
        "records_saved": records_saved,
    }


if __name__ == "__main__":

    result = ingest_from_csv("data/sample_stock_data.csv")

    print("CSV ingestion completed!")
    print("Stocks:", result["symbols"])
    print("Source:", result["source"])
    print("Records saved:", result["records_saved"])
