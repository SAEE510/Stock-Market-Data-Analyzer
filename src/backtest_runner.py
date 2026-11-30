
"""Connect stock analysis with the backtesting engine."""

from src.analysis import analyze_stock
from src.backtester import backtest_strategy


def run_stock_backtest(
    symbol,
    start_date=None,
    end_date=None,
    initial_capital=100000,
    quantity=1,
    transaction_cost=0.001,
    short_period=20,
    long_period=50,
    rsi_period=14,
):
    """Analyze a stored stock and backtest its trading signals."""

    # Generate technical indicators and trading signals.
    analysis = analyze_stock(
        symbol,
        start_date=start_date,
        end_date=end_date,
        short_period=short_period,
        long_period=long_period,
        rsi_period=rsi_period,
    )

    # Simulate trades using the generated signals.
    backtest = backtest_strategy(
        analysis,
        initial_capital=initial_capital,
        quantity=quantity,
        transaction_cost=transaction_cost,
    )

    return {
        "symbol": symbol.strip().upper(),
        "analysis": analysis,
        "trades": backtest["trades"],
        "equity_curve": backtest["equity_curve"],
        "metrics": backtest["metrics"],
    }
