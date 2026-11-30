

\# Backtesting Engine



\## Overview



The backtesting engine simulates a stock trading strategy using historical daily stock prices and generated trading signals.



It connects the technical analysis module with a simulated portfolio to evaluate historical strategy performance.



\## Strategy



The project uses a moving-average crossover strategy with RSI confirmation.



\- Short SMA: 20 days

\- Long SMA: 50 days

\- RSI: 14 days



\### Trading rules



\- BUY: Short SMA crosses above Long SMA and RSI is below 70.

\- SELL: Short SMA crosses below Long SMA and RSI is above 30.

\- HOLD: No qualifying trading signal.



\## Execution Rules



\- Trading signals are executed at the next trading day's opening price.

\- The strategy supports long-only positions.

\- A position is opened only when sufficient cash is available.

\- A position is closed when a SELL signal is executed.

\- Transaction costs are applied to both purchases and sales.

\- Remaining open positions are valued using the latest closing price.



\## Performance Metrics



The engine calculates:



\- Initial capital

\- Final portfolio equity

\- Total return percentage

\- Total completed trades

\- Winning trade percentage

\- Maximum drawdown percentage

\- Whether a position remains open



\## Example Backtest



Stock: RELIANCE.NS



Historical data: 247 records



Initial capital: Rs. 100,000



Transaction cost: 0.1% per transaction



Strategy parameters:

\- Short SMA: 20

\- Long SMA: 50

\- RSI: 14



Observed results from the test run:



\- Final equity: Rs. 99,844.58

\- Total return: -0.1554%

\- Completed trades: 3

\- Win rate: 0%

\- Maximum drawdown: 0.1554%

\- Open position: No



These figures represent one historical test run and are not guaranteed future results.



\## Limitations



\- No slippage is included.

\- Taxes and brokerage charges beyond the configured transaction cost are not modeled.

\- Partial order execution is not supported.

\- Short selling is not supported.

\- Open positions are marked to market rather than automatically liquidated.

\- Historical performance does not guarantee future results.



\## Disclaimer



This project is developed for educational and analytical purposes only. It does not provide financial advice or guaranteed trading returns.



