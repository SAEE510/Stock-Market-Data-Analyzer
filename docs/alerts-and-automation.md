

\# Alerts and Automation



\## Overview



The Stock Market Data Analyzer includes an automated stock monitoring and alert system.



It refreshes registered stock market data using Yahoo Finance, analyzes updated prices, and records BUY and SELL trading signal alerts.



\## Features



\- Automatic Yahoo Finance data refresh.

\- Rolling 14-day historical data updates.

\- BUY and SELL signal detection.

\- Duplicate alert prevention.

\- SQLite alert storage.

\- Per-stock error handling.

\- Automated weekday scheduling.

\- Logging of scheduler activity.



\## Alert Engine



The alert engine analyzes historical stock prices and checks the latest trading signal.



Supported signals:



\- BUY

\- SELL

\- HOLD



Only BUY and SELL signals generate alerts.



Each alert stores:

\- Stock symbol

\- Alert type

\- Signal date

\- Trigger price

\- Alert message

\- Creation timestamp



Duplicate alerts are prevented using a unique database constraint on stock symbol, alert type, and signal date.



\## Automation



The scheduler is implemented using APScheduler.



Schedule:

\- Days: Monday to Friday

\- Time: 6:00 PM

\- Timezone: Asia/Kolkata



For each registered stock, the scheduler:



1\. Downloads recent historical market data.

2\. Saves updated records to SQLite.

3\. Analyzes the updated stock data.

4\. Checks for BUY or SELL signals.

5\. Records new alerts.

6\. Logs the result.



A failure for one stock does not prevent the remaining stocks from being processed.



\## Running the Scheduler



From the project root:



```powershell

.\\.venv\\Scripts\\python.exe -m jobs.alert\_scheduler

```



The scheduler runs continuously and checks stocks at its configured weekday schedule.



Press Ctrl+C to stop it.



\## Testing



Run the complete test suite:



```powershell

.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v

```



The project currently has 91 passing tests.



\## Limitations



\- Yahoo Finance data availability depends on the external service.

\- The scheduler must remain running for automatic execution.

\- Alerts are based on the latest generated trading signal.

\- This system does not execute trades.

\- Trading signals are educational indicators, not financial advice.



