# API Contract — Stock Market Data Analyzer



## 1. Purpose



This document defines how the Next.js frontend communicates with the FastAPI backend.



The frontend sends HTTP requests. The backend processes those requests and returns JSON responses.



## 2. Backend Base URL



During local development:



http://127.0.0.1:8000



## 3. API Endpoints



### 3.1 Health Check



- Method: GET

- Path: /health

- Purpose: Check whether the backend is running.



Example response:



```json

{

&#x20; "status": "ok",

&#x20; "message": "Stock Market Data Analyzer API is running"

}

```



### 3.2 Historical Stock Data



- Method: GET

- Path: /api/stocks/{symbol}/history

- Purpose: Retrieve historical stock prices.



Query parameters:



- start: Start date in YYYY-MM-DD format.

- end: End date in YYYY-MM-DD format.



Example request:



GET /api/stocks/AAPL/history?start=2025-01-01\&end=2025-01-31



Example response:



```json

{

&#x20; "symbol": "AAPL",

&#x20; "currency": "USD",

&#x20; "data": \[

&#x20;   {

&#x20;     "date": "2025-01-02",

&#x20;     "open": 248.93,

&#x20;     "high": 251.14,

&#x20;     "low": 244.68,

&#x20;     "close": 243.85,

&#x20;     "volume": 55740700

&#x20;   }

&#x20; ]

}

```



The values above are illustrative.



### 3.3 Stock Analysis



- Method: GET

- Path: /api/stocks/{symbol}/analysis

- Purpose: Return calculated stock performance and risk statistics.



Planned fields include:



- Symbol

- First and latest closing price

- Period return

- Annualized historical volatility

- Observation count



### 3.4 Technical Indicators



- Method: GET

- Path: /api/stocks/{symbol}/indicators

- Purpose: Return calculated technical indicators.



Planned indicators:



- Simple Moving Average (SMA)

- Relative Strength Index (RSI)

- Moving Average Convergence Divergence (MACD)

- Bollinger Bands



### 3.5 Stock Report



- Method: GET

- Path: /api/stocks/{symbol}/report

- Purpose: Generate or retrieve a stock analysis report.



## 4. Error Handling



The backend will use standard HTTP status codes.



| Status | Meaning |

|---|---|

| 200 | Request successful |

| 400 | Invalid request or date range |

| 404 | Requested data not found |

| 422 | Request validation failed |

| 500 | Internal server error |



Example error response:



```json

{

&#x20; "detail": "Invalid date range"

}

```



## 5. Data Format Rules



- API responses use JSON.

- Dates use YYYY-MM-DD format.

- Prices are numeric values.

- Volume is an integer.

- Missing data must not be silently replaced with fabricated values.

- Currency must be identified where available.



## 6. Frontend Responsibilities



Next.js will:



1\. Collect stock symbols and date ranges.

2\. Send HTTP requests to FastAPI.

3\. Handle loading and error states.

4\. Display returned data in tables and charts.



## 7. Backend Responsibilities



FastAPI will:



1\. Receive and validate requests.

2\. Call the appropriate Python modules.

3\. Retrieve or calculate the required data.

4\. Return consistent JSON responses.

5\. Handle errors with appropriate HTTP status codes.



## 8. Development Configuration



The frontend will communicate with the backend through a configurable API base URL.



For local development:



http://127.0.0.1:8000



The frontend configuration will be kept separate from application code.



---



\*\*Project:\*\* Stock Market Data Analyzer  

\*\*Document:\*\* API Contract  

\*\*Version:\*\* 1.0  

\*\*Status:\*\* Planned interface; implementation comes in later milestones.

