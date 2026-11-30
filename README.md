@'

\# Stock Market Data Analyzer



A full-stack stock market analysis application built with Python, FastAPI, SQLite, Next.js, and React. It ingests historical stock data, calculates technical indicators, generates trading signals, backtests strategies, manages portfolio transactions, and visualizes market information through a web dashboard.



> \*\*Disclaimer:\*\* This project is for educational and analytical purposes only. It does not provide financial or investment advice.



\## Features



\- \*\*Historical data ingestion:\*\* Import stock market data from Yahoo Finance using `yfinance` or local CSV files.

\- \*\*Data management:\*\* Store and retrieve historical stock data using SQLite.

\- \*\*Technical analysis:\*\* Calculate Simple Moving Averages (SMA), Exponential Moving Average (EMA), and Relative Strength Index (RSI).

\- \*\*Trading signals:\*\* Generate rule-based BUY, SELL, and HOLD signals.

\- \*\*Backtesting:\*\* Evaluate trading strategies against historical market data.

\- \*\*Portfolio management:\*\* Create portfolios, record BUY/SELL transactions, and calculate cash balances, holdings, and profit/loss.

\- \*\*Alerts and automation:\*\* Run scheduled stock monitoring and alert checks.

\- \*\*REST API:\*\* Access stock analysis and portfolio information through FastAPI.

\- \*\*Interactive dashboard:\*\* Explore stock prices, technical indicators, watchlists, and portfolio performance through a Next.js frontend.



\## Technology Stack



| Component | Technologies |

|---|---|

| Backend | Python, FastAPI |

| Frontend | Next.js, React, TypeScript |

| Data processing | Pandas, NumPy |

| Market data | yfinance, CSV |

| Database | SQLite |

| Visualization | Recharts |

| Technical analysis | Python, Pandas, NumPy |

| Testing | Python unittest |

| Version control | Git |



\## Project Structure



```text

Stock-Market-Data-Analyzer/

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ api/                    # FastAPI application

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ apps/

Ã¢â€â€š   Ã¢â€â€Ã¢â€â‚¬Ã¢â€â‚¬ web/                # Next.js frontend

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ data/                   # Sample CSV data

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ db/                     # SQLite database and operations

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ docs/                   # Technical documentation

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ jobs/                   # Scheduled automation jobs

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ src/                    # Analysis and business logic

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ tests/                  # Automated tests

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ .gitignore

Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ README.md

Ã¢â€â€Ã¢â€â‚¬Ã¢â€â‚¬ requirements.txt

```


## Dashboard Screenshots

Explore the Stock Market Data Analyzer dashboard.

### 1. Main Dashboard
![Main Dashboard](images/dashboard1.png)

### 2. Stock Analysis
![Stock Analysis](images/dashboard2.png)

### 3. Portfolio Management
![Portfolio Management](images/dashboard3.png)