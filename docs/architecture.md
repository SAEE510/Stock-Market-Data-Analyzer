# Stock Market Data Analyzer

## System Architecture and Technology Stack

### 1. Project Overview

The Stock Market Data Analyzer is a full-stack application designed to retrieve, store, analyze, and visualize historical stock market data.

The application supports technical indicators, rule-based trading signals, strategy backtesting, portfolio accounting, automated alerts, and an interactive web dashboard.

It is intended for educational and analytical purposes and does not provide financial advice.

### 2. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | Next.js, React, TypeScript | Interactive web dashboard |
| Backend | Python, FastAPI | REST API and request handling |
| Data processing | Pandas, NumPy | Data cleaning and calculations |
| Market data | yfinance, CSV | Historical stock data |
| Database | SQLite | Persistent data storage |
| Visualization | Recharts | Interactive stock charts |
| Scheduling | APScheduler | Automated alert checks |
| Testing | Python unittest | Automated testing |
| Version control | Git, GitHub | Source-code management |

### 3. System Architecture

The application follows a frontend-backend architecture.

1. The Next.js frontend requests stock and portfolio information.
2. The FastAPI backend validates requests and coordinates application operations.
3. Python modules retrieve, clean, and analyze stock market data.
4. SQLite stores historical prices, stock information, and portfolio records.
5. FastAPI returns structured JSON responses.
6. Next.js displays charts, indicators, watchlists, and portfolio summaries.

### 4. Data Sources

The application supports:

- Yahoo Finance data through the `yfinance` Python library.
- Local CSV files containing historical stock market data.

The sample dataset is available in `data/sample_stock_data.csv`.

External data availability depends on the provider and network connectivity.

### 5. Backend Module Responsibilities

#### Core analysis modules

| Module | Responsibility |
|---|---|
| `src/data_loader.py` | Load historical stock data |
| `src/ingestion.py` | Retrieve and ingest market data |
| `src/data_cleaner.py` | Clean and validate market data |
| `src/indicators.py` | Calculate technical indicators |
| `src/signals.py` | Generate trading signals |
| `src/analysis.py` | Coordinate stock analysis |
| `src/backtester.py` | Execute historical strategy backtests |
| `src/backtest_runner.py` | Run backtesting workflows |
| `src/portfolio.py` | Calculate portfolio summaries and performance |
| `src/alerts.py` | Evaluate stock alert conditions |

#### API modules

| Module | Responsibility |
|---|---|
| `api/main.py` | Configure FastAPI and expose REST endpoints |

#### Database modules

| Module | Responsibility |
|---|---|
| `db/database.py` | Manage SQLite connections |
| `db/operations.py` | Perform stock database operations |
| `db/portfolio_operations.py` | Manage portfolio records and transactions |
| `db/schema.sql` | Define database tables and schema |

#### Automation

| Module | Responsibility |
|---|---|
| `jobs/alert_scheduler.py` | Schedule stock refresh and alert checks |

### 6. Implemented API Endpoints

The FastAPI backend exposes the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Check backend status |
| GET | `/stocks` | List available stocks |
| GET | `/stocks/{symbol}` | Retrieve stock information |
| GET | `/stocks/{symbol}/analysis` | Retrieve stock analysis and indicators |
| POST | `/portfolios` | Create a portfolio |
| GET | `/portfolios/{portfolio_id}` | Retrieve portfolio summary |
| GET | `/portfolios/{portfolio_id}/transactions` | List portfolio transactions |
| POST | `/portfolios/{portfolio_id}/transactions` | Add a BUY or SELL transaction |

Interactive API documentation is available at `/docs` when the backend is running.

See `docs/api-endpoints.md` for request examples and validation details.

### 7. Frontend Responsibilities

The frontend is located in `apps/web`.

It uses Next.js, React, TypeScript, and Recharts.

The dashboard provides:

- Stock market overview.
- Historical stock price charts.
- Technical indicator summaries.
- RSI, SMA, and EMA values.
- Rule-based trading signals.
- Stock watchlist.
- Portfolio value and profit/loss summaries.
- Portfolio holdings and available cash.

The frontend communicates with the FastAPI backend through its API client in `apps/web/src/lib/api.ts`.

The default local API address is `http://127.0.0.1:8000`.

### 8. Database Responsibilities

SQLite provides persistent storage for the application.

The database supports:

- Stock symbols and metadata.
- Historical stock market prices.
- Portfolio records.
- Portfolio transactions.
- Portfolio accounting and related operations.

Database structure and implementation are documented in:

- `docs/database-schema.md`
- `docs/portfolio-accounting.md`

Local database files are excluded from version control.

### 9. Automated Testing

The project uses Python's built-in `unittest` framework.

Tests cover:

- Data loading and cleaning.
- Market data ingestion.
- Technical indicators.
- Trading signals.
- Stock analysis.
- Backtesting.
- Portfolio accounting.
- Database operations.
- API endpoints.
- Alerts and scheduling.

Run the complete test suite from the project root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### 10. Project Structure

```text
Stock-Market-Data-Analyzer/
|
|-- api/
|   |-- __init__.py
|   |-- main.py
|
|-- apps/
|   |-- web/
|       |-- public/
|       |-- src/
|       |-- package.json
|       |-- package-lock.json
|
|-- data/
|   |-- sample_stock_data.csv
|
|-- db/
|   |-- database.py
|   |-- operations.py
|   |-- portfolio_operations.py
|   |-- schema.sql
|
|-- docs/
|-- jobs/
|   |-- alert_scheduler.py
|
|-- src/
|   |-- alerts.py
|   |-- analysis.py
|   |-- backtester.py
|   |-- backtest_runner.py
|   |-- data_cleaner.py
|   |-- data_loader.py
|   |-- indicators.py
|   |-- ingestion.py
|   |-- portfolio.py
|   |-- signals.py
|
|-- tests/
|-- .gitignore
|-- README.md
|-- requirements.txt
```

### 11. Development Milestones

- M0: Development environment setup.
- M1: Architecture and technology stack.
- M2: Database schema and SQLite storage.
- M3: Historical data ingestion.
- M4: Technical indicators and trading signals.
- M5: Backtesting engine.
- M6: Portfolio accounting.
- M7: FastAPI backend.
- M8: Alerts and automation.
- M9: Next.js dashboard and visualization.
- M10: Packaging, documentation, and GitHub preparation.

### 12. Important Notes

- This project is for educational and analytical purposes, not financial advice.
- API keys, secrets, and environment files must not be committed to GitHub.
- Python virtual environments and frontend dependencies must remain excluded from version control.
- Local SQLite databases and backup files are excluded from version control.
- Historical price returns do not necessarily represent total returns, which may include dividends.
- External market data availability and accuracy depend on the data provider.

---

**Document:** System Architecture and Technology Stack  
**Project:** Stock Market Data Analyzer  
**Version:** 2.0