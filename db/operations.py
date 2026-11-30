
"""CRUD operations for the Stock Market Data Analyzer."""

from contextlib import contextmanager
from db.database import get_connection


@contextmanager
def _database_connection():
    """Manage database transactions and always close the connection."""

    connection = get_connection()

    try:
        with connection:
            yield connection
    finally:
        connection.close()


def add_stock(symbol, company_name=None, exchange=None, currency="INR"):
    """Add a new stock to the database."""

    symbol = symbol.strip().upper()

    with _database_connection() as conn:
        conn.execute(
            """
            INSERT INTO stocks (symbol, company_name, exchange, currency)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(symbol) DO UPDATE SET
                company_name = COALESCE(excluded.company_name, stocks.company_name),
                exchange = COALESCE(excluded.exchange, stocks.exchange),
                currency = COALESCE(excluded.currency, stocks.currency)
            """,
            (symbol, company_name, exchange, currency),
        )


def save_historical_prices(records):
    """Save multiple historical price records.

    Each record must contain:
    symbol, trade_date, open, high, low, close, volume.
    Optional fields: adj_close, source.
    """

    if not records:
        return 0

    rows = []

    for record in records:
        rows.append((
            record["symbol"].strip().upper(),
            record["trade_date"],
            record["open"],
            record["high"],
            record["low"],
            record["close"],
            record.get("adj_close"),
            record["volume"],
            record.get("source", "yfinance"),
        ))

    with _database_connection() as conn:
        conn.executemany(
            """
            INSERT INTO historical_prices
            (symbol, trade_date, open, high, low, close,
             adj_close, volume, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(symbol, trade_date) DO UPDATE SET
                open = excluded.open,
                high = excluded.high,
                low = excluded.low,
                close = excluded.close,
                adj_close = excluded.adj_close,
                volume = excluded.volume,
                source = excluded.source
            """,
            rows,
        )

    return len(rows)


def get_stock(symbol):
    """Retrieve information about one stock."""

    with _database_connection() as conn:
        row = conn.execute(
            """
            SELECT symbol, company_name, exchange, currency, created_at
            FROM stocks
            WHERE symbol = ?
            """,
            (symbol.strip().upper(),),
        ).fetchone()

    if row is None:
        return None

    columns = [
        "symbol",
        "company_name",
        "exchange",
        "currency",
        "created_at",
    ]

    return dict(zip(columns, row))


def get_historical_prices(symbol, start_date=None, end_date=None):
    """Retrieve historical prices, optionally filtered by date."""

    query = """
        SELECT symbol, trade_date, open, high, low, close,
               adj_close, volume, source
        FROM historical_prices
        WHERE symbol = ?
    """

    params = [symbol.strip().upper()]

    if start_date:
        query += " AND trade_date >= ?"
        params.append(start_date)

    if end_date:
        query += " AND trade_date <= ?"
        params.append(end_date)

    query += " ORDER BY trade_date ASC"

    with _database_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    columns = [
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

    return [dict(zip(columns, row)) for row in rows]


def delete_stock(symbol):
    """Delete a stock and its associated historical prices."""

    with _database_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM stocks WHERE symbol = ?",
            (symbol.strip().upper(),),
        )

        return cursor.rowcount > 0
