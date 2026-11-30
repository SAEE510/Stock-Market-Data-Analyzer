
"""Portfolio accounting and valuation."""

import math

import pandas as pd

from db.operations import get_historical_prices
from db.portfolio_operations import (
    get_portfolio,
    get_portfolio_transactions,
)


def calculate_portfolio_summary(portfolio_id, current_prices=None):
    """Calculate cash, holdings, and portfolio profit/loss.

    Args:
        portfolio_id: ID of the portfolio.
        current_prices: Optional dictionary such as
            {"RELIANCE.NS": 1400, "TCS.NS": 3200}.

        If current_prices is omitted, the latest stored closing
        price for each holding is used.
    """

    portfolio = get_portfolio(portfolio_id)

    if portfolio is None:
        raise ValueError("Portfolio does not exist.")

    transactions = get_portfolio_transactions(portfolio_id)

    if current_prices is not None and not isinstance(current_prices, dict):
        raise ValueError("Current prices must be provided as a dictionary.")

    cash = float(portfolio["initial_cash"])
    holdings = {}
    realized_profit_loss = 0.0

    # Reconstruct portfolio holdings from the transaction ledger.
    for transaction in transactions:

        symbol = transaction["symbol"]
        transaction_type = transaction["transaction_type"]
        quantity = transaction["quantity"]
        price = transaction["price"]
        transaction_cost = transaction["transaction_cost"]

        if symbol not in holdings:
            holdings[symbol] = {
                "quantity": 0,
                "average_cost": 0.0,
            }

        holding = holdings[symbol]

        if transaction_type == "BUY":

            total_purchase_cost = (
                quantity * price + transaction_cost
            )

            new_quantity = holding["quantity"] + quantity

            total_existing_cost = (
                holding["quantity"] * holding["average_cost"]
            )

            holding["average_cost"] = (
                total_existing_cost + total_purchase_cost
            ) / new_quantity

            holding["quantity"] = new_quantity
            cash -= total_purchase_cost

        elif transaction_type == "SELL":

            cost_of_shares_sold = (
                quantity * holding["average_cost"]
            )

            sale_proceeds = (
                quantity * price - transaction_cost
            )

            realized_profit_loss += (
                sale_proceeds - cost_of_shares_sold
            )

            holding["quantity"] -= quantity
            cash += sale_proceeds

    # Calculate current market value of remaining holdings.
    holdings_summary = []
    total_market_value = 0.0
    total_cost_basis = 0.0
    unrealized_profit_loss = 0.0

    for symbol, holding in holdings.items():

        quantity = holding["quantity"]

        # Ignore stocks that have been completely sold.
        if quantity == 0:
            continue

        # Use a supplied price if available.
        if current_prices is not None and symbol in current_prices:

            current_price = current_prices[symbol]

        else:
            # Otherwise, use the latest stored closing price.
            price_history = get_historical_prices(symbol)

            if not price_history:
                raise ValueError(
                    f"No historical prices available for {symbol}."
                )

            current_price = price_history[-1]["close"]

        if (
            not isinstance(current_price, (int, float))
            or isinstance(current_price, bool)
            or not math.isfinite(current_price)
            or current_price <= 0
        ):
            raise ValueError(
                f"Invalid current price for {symbol}."
            )

        average_cost = holding["average_cost"]

        cost_basis = quantity * average_cost
        market_value = quantity * current_price

        unrealized_pnl = market_value - cost_basis

        holdings_summary.append({
            "symbol": symbol,
            "quantity": quantity,
            "average_cost": average_cost,
            "current_price": float(current_price),
            "cost_basis": cost_basis,
            "market_value": market_value,
            "unrealized_profit_loss": unrealized_pnl,
        })

        total_cost_basis += cost_basis
        total_market_value += market_value
        unrealized_profit_loss += unrealized_pnl

    total_portfolio_value = cash + total_market_value

    total_profit_loss = (
        realized_profit_loss + unrealized_profit_loss
    )

    return {
        "portfolio_id": portfolio["id"],
        "portfolio_name": portfolio["name"],
        "currency": portfolio["currency"],
        "initial_cash": float(portfolio["initial_cash"]),
        "available_cash": cash,
        "total_cost_basis": total_cost_basis,
        "total_market_value": total_market_value,
        "total_portfolio_value": total_portfolio_value,
        "realized_profit_loss": realized_profit_loss,
        "unrealized_profit_loss": unrealized_profit_loss,
        "total_profit_loss": total_profit_loss,
        "holdings": pd.DataFrame(
            holdings_summary,
            columns=[
                "symbol",
                "quantity",
                "average_cost",
                "current_price",
                "cost_basis",
                "market_value",
                "unrealized_profit_loss",
            ],
        ),
    }
