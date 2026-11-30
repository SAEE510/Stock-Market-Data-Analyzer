
"""Database operations for portfolio management."""

import math
from datetime import date

from db.database import get_connection
from db.operations import _database_connection


def create_portfolio(name, initial_cash, currency="INR"):
    """Create a new investment portfolio."""

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Portfolio name cannot be empty.")

    if not isinstance(initial_cash, (int, float)) or isinstance(initial_cash, bool):
        raise ValueError("Initial cash must be a valid number.")

    if not math.isfinite(initial_cash) or initial_cash < 0:
        raise ValueError("Initial cash must be non-negative and finite.")

    if not isinstance(currency, str) or not currency.strip():
        raise ValueError("Currency cannot be empty.")

    with _database_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO portfolios (name, initial_cash, currency)
            VALUES (?, ?, ?)
            """,
            (name.strip(), float(initial_cash), currency.strip().upper()),
        )

        return cursor.lastrowid


def get_portfolio(portfolio_id):
    """Retrieve one portfolio by its ID."""

    with _database_connection() as conn:
        row = conn.execute(
            """
            SELECT id, name, initial_cash, currency, created_at
            FROM portfolios
            WHERE id = ?
            """,
            (portfolio_id,),
        ).fetchone()

    if row is None:
        return None

    columns = ["id", "name", "initial_cash", "currency", "created_at"]
    return dict(zip(columns, row))


def get_portfolio_transactions(portfolio_id):
    """Retrieve all transactions for a portfolio."""

    with _database_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                portfolio_id,
                symbol,
                transaction_type,
                quantity,
                price,
                transaction_cost,
                transaction_date,
                created_at
            FROM portfolio_transactions
            WHERE portfolio_id = ?
            ORDER BY transaction_date ASC, id ASC
            """,
            (portfolio_id,),
        ).fetchall()

    columns = [
        "id",
        "portfolio_id",
        "symbol",
        "transaction_type",
        "quantity",
        "price",
        "transaction_cost",
        "transaction_date",
        "created_at",
    ]

    return [dict(zip(columns, row)) for row in rows]


def add_portfolio_transaction(
    portfolio_id,
    symbol,
    transaction_type,
    quantity,
    price,
    transaction_date,
    transaction_cost=0,
):
    """Record a BUY or SELL transaction.

    Transactions must be entered in chronological order.
    BUY transactions require sufficient cash.
    SELL transactions require sufficient existing shares.
    """

    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("Stock symbol cannot be empty.")

    symbol = symbol.strip().upper()

    if transaction_type not in {"BUY", "SELL"}:
        raise ValueError("Transaction type must be BUY or SELL.")

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")

    if not isinstance(price, (int, float)) or isinstance(price, bool):
        raise ValueError("Price must be a valid number.")

    if not math.isfinite(price) or price <= 0:
        raise ValueError("Price must be positive and finite.")

    if not isinstance(transaction_cost, (int, float)) or isinstance(transaction_cost, bool):
        raise ValueError("Transaction cost must be a valid number.")

    if not math.isfinite(transaction_cost) or transaction_cost < 0:
        raise ValueError("Transaction cost must be non-negative and finite.")

    try:
        parsed_date = date.fromisoformat(transaction_date)
    except (ValueError, TypeError):
        raise ValueError("Transaction date must use YYYY-MM-DD format.")

    with _database_connection() as conn:

        # Check whether the portfolio exists.
        portfolio = conn.execute(
            """
            SELECT initial_cash
            FROM portfolios
            WHERE id = ?
            """,
            (portfolio_id,),
        ).fetchone()

        if portfolio is None:
            raise ValueError("Portfolio does not exist.")

        # Check whether the stock exists.
        stock = conn.execute(
            "SELECT symbol FROM stocks WHERE symbol = ?",
            (symbol,),
        ).fetchone()

        if stock is None:
            raise ValueError(f"Stock {symbol} does not exist.")

        # Read previous transactions in chronological order.
        previous_transactions = conn.execute(
            """
            SELECT symbol, transaction_type, quantity, price,
                   transaction_cost, transaction_date
            FROM portfolio_transactions
            WHERE portfolio_id = ?
            ORDER BY transaction_date ASC, id ASC
            """,
            (portfolio_id,),
        ).fetchall()

        cash = float(portfolio[0])
        holdings = {}
        latest_date = None

        # Reconstruct the portfolio's current state.
        for transaction in previous_transactions:

            old_symbol, old_type, old_quantity, old_price, old_cost, old_date = transaction

            latest_date = old_date

            if old_type == "BUY":
                cash -= (old_quantity * old_price) + old_cost
                holdings[old_symbol] = (
                    holdings.get(old_symbol, 0) + old_quantity
                )

            else:
                cash += (old_quantity * old_price) - old_cost
                holdings[old_symbol] = (
                    holdings.get(old_symbol, 0) - old_quantity
                )

        # Require chronological transaction entry.
        if latest_date and parsed_date.isoformat() < latest_date:
            raise ValueError(
                "Transactions must be entered in chronological order."
            )

        # Validate and apply the proposed transaction.
        trade_value = quantity * price

        if transaction_type == "BUY":

            total_cost = trade_value + transaction_cost

            if cash + 1e-9 < total_cost:
                raise ValueError("Insufficient portfolio cash.")

        else:

            available_shares = holdings.get(symbol, 0)

            if available_shares < quantity:
                raise ValueError("Insufficient shares to sell.")

        # Insert the transaction.
        cursor = conn.execute(
            """
            INSERT INTO portfolio_transactions (
                portfolio_id,
                symbol,
                transaction_type,
                quantity,
                price,
                transaction_cost,
                transaction_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                portfolio_id,
                symbol,
                transaction_type,
                quantity,
                float(price),
                float(transaction_cost),
                parsed_date.isoformat(),
            ),
        )

        return cursor.lastrowid
