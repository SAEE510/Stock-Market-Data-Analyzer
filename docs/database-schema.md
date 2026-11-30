# Database Schema - Stock Market Data Analyzer

## 1. Database Overview

The application will use SQLite for persistent storage.

Database filename: stock_market.db

## 2. Table: stocks

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| symbol | TEXT | PRIMARY KEY | Stock ticker |
| company_name | TEXT | Optional | Company name |
| exchange | TEXT | Optional | Stock exchange |
| currency | TEXT | Optional | Trading currency |
| created_at | TEXT | NOT NULL | Record creation timestamp |

## 3. Table: historical_prices

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY | Unique record ID |
| symbol | TEXT | NOT NULL, FOREIGN KEY | Stock ticker |
| trade_date | TEXT | NOT NULL | Trading date |
| open | REAL | NOT NULL | Opening price |
| high | REAL | NOT NULL | Highest price |
| low | REAL | NOT NULL | Lowest price |
| close | REAL | NOT NULL | Closing price |
| adj_close | REAL | Optional | Adjusted closing price |
| volume | INTEGER | Optional | Trading volume |
| source | TEXT | Optional | Data source |

A stock must have no more than one historical price record per trading date.

A UNIQUE constraint will be applied to (symbol, trade_date).

The symbol column references stocks.symbol.

## 4. Relationships

One stock can have many historical price records.

Relationship: stocks.symbol -> historical_prices.symbol

This is a one-to-many relationship.

## 5. Data Integrity Rules

- Stock symbols must be unique.
- Historical prices must reference an existing stock.
- Duplicate records for the same stock and date are not allowed.
- Price fields must contain valid numeric values.
- Trading dates use YYYY-MM-DD format.
- SQLite foreign-key enforcement must be enabled.
- Price values must not be negative.
- The high price must not be lower than the low price.

## 6. Future Tables

- analysis_runs: Track analysis operations.
- indicator_values: Store calculated technical indicators.
- portfolios: Store portfolio information.
- transactions: Store buy and sell transactions.

These tables will be designed in their respective milestones.

## 7. Database Design Objective

The initial database will provide reliable storage for stock metadata and historical market prices.

The schema will be expanded as the application develops.

---

Project: Stock Market Data Analyzer
Document: Database Schema
Version: 1.0
