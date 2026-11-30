
"""Backtesting engine for historical stock trading strategies."""

import pandas as pd


def backtest_strategy(
    data,
    initial_capital=100000,
    quantity=1,
    transaction_cost=0.001,
):
    """
    Simulate a long-only trading strategy.

    Signals are executed at the next trading day's opening price.

    transaction_cost is a fraction of each transaction value.
    For example, 0.001 means 0.1% per transaction.
    """

    if data is None or data.empty:
        raise ValueError("Input stock data is empty.")

    required_columns = {"trade_date", "open", "close", "signal"}

    missing_columns = required_columns - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if initial_capital <= 0:
        raise ValueError("Initial capital must be greater than zero.")

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    if transaction_cost < 0 or transaction_cost >= 1:
        raise ValueError(
            "Transaction cost must be between 0 (inclusive) and 1."
        )

    df = data.copy()

    # Sort data chronologically.
    df["trade_date"] = pd.to_datetime(df["trade_date"])
    df = df.sort_values("trade_date").reset_index(drop=True)

    # Validate signals.
    valid_signals = {"BUY", "SELL", "HOLD"}

    if not set(df["signal"].dropna()).issubset(valid_signals):
        raise ValueError("Signals must be BUY, SELL, or HOLD.")

    if df["signal"].isna().any():
        raise ValueError("Signals cannot contain missing values.")

    if df[["open", "close"]].isna().any().any():
        raise ValueError("Opening and closing prices cannot be missing.")

    if (df[["open", "close"]] <= 0).any().any():
        raise ValueError("Prices must be greater than zero.")

    cash = float(initial_capital)
    shares = 0

    entry_price = None
    entry_date = None
    entry_fee = 0.0

    trades = []
    equity_records = []

    # The signal from the previous day is executed today.
    for index, row in df.iterrows():

        execution_signal = (
            df.loc[index - 1, "signal"] if index > 0 else "HOLD"
        )

        execution_price = float(row["open"])
        trade_date = row["trade_date"]

        # Execute BUY at today's opening price.
        if execution_signal == "BUY" and shares == 0:

            purchase_value = execution_price * quantity
            fee = purchase_value * transaction_cost
            total_cost = purchase_value + fee

            if cash >= total_cost:
                cash -= total_cost
                shares = quantity

                entry_price = execution_price
                entry_date = trade_date
                entry_fee = fee

        # Execute SELL at today's opening price.
        elif execution_signal == "SELL" and shares > 0:

            sale_value = execution_price * shares
            exit_fee = sale_value * transaction_cost

            cash += sale_value - exit_fee

            profit_loss = (
                (execution_price - entry_price) * shares
                - entry_fee
                - exit_fee
            )

            trades.append({
                "entry_date": entry_date,
                "exit_date": trade_date,
                "entry_price": entry_price,
                "exit_price": execution_price,
                "quantity": shares,
                "profit_loss": profit_loss,
            })

            shares = 0
            entry_price = None
            entry_date = None
            entry_fee = 0.0

        # Calculate portfolio value at the day's closing price.
        market_value = shares * float(row["close"])
        equity = cash + market_value

        equity_records.append({
            "trade_date": trade_date,
            "cash": cash,
            "shares": shares,
            "market_value": market_value,
            "equity": equity,
        })

    # Create result DataFrames.
    trades_df = pd.DataFrame(
        trades,
        columns=[
            "entry_date",
            "exit_date",
            "entry_price",
            "exit_price",
            "quantity",
            "profit_loss",
        ],
    )

    equity_curve = pd.DataFrame(equity_records)

    # Calculate performance metrics.
    final_equity = float(equity_curve["equity"].iloc[-1])

    total_return = (
        (final_equity - initial_capital) / initial_capital
    ) * 100

    total_trades = len(trades_df)

    if total_trades > 0:
        winning_trades = (
            trades_df["profit_loss"] > 0
        ).sum()

        win_rate = (winning_trades / total_trades) * 100
    else:
        win_rate = 0.0

    running_peak = equity_curve["equity"].cummax()

    drawdown = (
        (equity_curve["equity"] - running_peak)
        / running_peak
    ) * 100

    max_drawdown = abs(float(drawdown.min()))

    return {
        "trades": trades_df,
        "equity_curve": equity_curve,
        "metrics": {
            "initial_capital": float(initial_capital),
            "final_equity": final_equity,
            "total_return_percent": float(total_return),
            "total_trades": total_trades,
            "win_rate_percent": float(win_rate),
            "max_drawdown_percent": max_drawdown,
            "open_position": shares > 0,
        },
    }
