# Data Flow and Module Communication

## Stock Market Data Analyzer



### 1. Objective



This document explains how the frontend, backend, Python modules, external data sources, and database communicate.



### 2. Main Application Flow



1\. The user enters a stock symbol and date range in Next.js.

2\. Next.js sends an HTTP request to FastAPI.

3\. FastAPI validates the request.

4\. FastAPI calls the Python analysis coordinator.

5\. The coordinator requests historical data from the data loader.

6\. The data loader retrieves data from Yahoo Finance or a CSV file.

7\. The data is cleaned and checked.

8\. The database layer stores or retrieves historical records when required.

9\. The analysis module calculates financial statistics and indicators.

10\. FastAPI converts the results into JSON.

11\. Next.js displays the returned information.



### 3. Module Responsibilities



| Module | Main Responsibility |

|---|---|

| api/main.py | FastAPI application and API routes |

| src/data_loader.py | Download and load historical stock data |

| src/analyzer.py | Coordinate analysis operations |

| src/analysis.py | Calculate returns, volatility and indicators |

| src/visualization.py | Prepare chart-related data |

| src/reporting.py | Generate analysis reports |

| db/database.py | Manage SQLite connections and queries |

| db/models.py | Define database structures |



### 4. Data Input



The application supports two initial data sources.



#### Yahoo Finance



The yfinance library will be used to retrieve historical market data.



#### CSV



The application will support locally stored CSV files as an alternative input source.



Both sources should produce a consistent tabular data structure for further processing.



### 5. Data Validation and Cleaning



Before analysis, the application should:



- Check that required columns exist.

- Convert dates into a consistent date format.

- Sort records chronologically.

- Detect duplicate dates.

- Check missing and invalid price values.

- Validate numeric price and volume fields.



Invalid or incomplete records should be handled explicitly rather than silently treated as valid data.



### 6. Analysis Processing



The analysis module will initially support:



- Daily percentage returns.

- Simple Moving Averages.

- Relative Strength Index.

- Moving Average Convergence Divergence.

- Bollinger Bands.

- Historical volatility.

- Period price returns.



### 7. Database Communication



SQLite will be responsible for persistent storage.



The database layer will provide operations to:



- Create database connections.

- Insert historical price records.

- Retrieve historical records.

- Avoid unnecessary duplicate records.

- Store future analysis and portfolio information.



The detailed database schema will be designed in M2.



### 8. API Response



The backend will return structured JSON responses.



A historical data response will contain:



- Stock symbol.

- Currency, when available.

- Historical dates.

- Open, high, low and closing prices.

- Trading volume.



An analysis response will contain calculated metrics and relevant analysis results.



### 9. Error Handling



The application should handle:



- Invalid stock symbols.

- Invalid date ranges.

- Missing CSV files.

- Unavailable external data.

- Empty historical datasets.

- Database connection failures.

- Unexpected internal errors.



Errors should be returned using appropriate HTTP status codes and clear messages.



### 10. Frontend Communication



Next.js will communicate with FastAPI using HTTP requests and JSON.



The frontend should provide:



- Loading indicators.

- Input validation.

- Error messages.

- Historical price tables.

- Interactive charts.

- Stock performance summaries.



### 11. Development Principles



- Keep modules independent and focused.

- Avoid placing analysis calculations directly inside API routes.

- Keep database operations separate from analysis logic.

- Reuse common data validation functions.

- Write tests for important calculations and data-loading operations.

- Do not fabricate missing market data.



---



\*\*Project:\*\* Stock Market Data Analyzer  

\*\*Document:\*\* Data Flow and Module Communication  

\*\*Version:\*\* 1.0  

\*\*Status:\*\* Planned design

