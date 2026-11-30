
-- Stock Market Data Analyzer
-- Initial SQLite database schema

-- Table 1: Stock information
CREATE TABLE IF NOT EXISTS stocks (
    symbol TEXT PRIMARY KEY,
    company_name TEXT,
    exchange TEXT,
    currency TEXT DEFAULT 'INR',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    CHECK (length(symbol) > 0)
);

-- Table 2: Historical daily stock prices
CREATE TABLE IF NOT EXISTS historical_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    symbol TEXT NOT NULL,
    trade_date TEXT NOT NULL,

    open REAL NOT NULL CHECK (open > 0),
    high REAL NOT NULL CHECK (high > 0),
    low REAL NOT NULL CHECK (low > 0),
    close REAL NOT NULL CHECK (close > 0),
    adj_close REAL CHECK (adj_close IS NULL OR adj_close > 0),

    volume INTEGER NOT NULL CHECK (volume >= 0),
    source TEXT DEFAULT 'yfinance',

    FOREIGN KEY (symbol)
        REFERENCES stocks(symbol)
        ON DELETE CASCADE,

    UNIQUE (symbol, trade_date),

    CHECK (high >= low),
    CHECK (high >= open AND high >= close),
    CHECK (low <= open AND low <= close)
);


-- Table 3: Investment portfolios
CREATE TABLE IF NOT EXISTS portfolios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL UNIQUE,
    initial_cash REAL NOT NULL CHECK (initial_cash >= 0),
    currency TEXT DEFAULT 'INR',

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    CHECK (length(trim(name)) > 0)
);


-- Table 4: Portfolio transaction ledger
CREATE TABLE IF NOT EXISTS portfolio_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    portfolio_id INTEGER NOT NULL,
    symbol TEXT NOT NULL,

    transaction_type TEXT NOT NULL
        CHECK (transaction_type IN ('BUY', 'SELL')),

    quantity INTEGER NOT NULL CHECK (quantity > 0),
    price REAL NOT NULL CHECK (price > 0),
    transaction_cost REAL NOT NULL DEFAULT 0
        CHECK (transaction_cost >= 0),

    transaction_date TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (portfolio_id)
        REFERENCES portfolios(id)
        ON DELETE CASCADE,

    FOREIGN KEY (symbol)
        REFERENCES stocks(symbol)
        ON DELETE RESTRICT
);


-- Indexes for faster portfolio transaction queries
CREATE INDEX IF NOT EXISTS idx_portfolio_transactions_portfolio
ON portfolio_transactions(portfolio_id);

CREATE INDEX IF NOT EXISTS idx_portfolio_transactions_symbol
ON portfolio_transactions(symbol);

CREATE INDEX IF NOT EXISTS idx_portfolio_transactions_date
ON portfolio_transactions(transaction_date);


-- Table 5: Stock signal alerts
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    symbol TEXT NOT NULL,

    alert_type TEXT NOT NULL
        CHECK (alert_type IN ('BUY', 'SELL')),

    signal_date TEXT NOT NULL,

    trigger_price REAL NOT NULL
        CHECK (trigger_price > 0),

    message TEXT NOT NULL,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (symbol)
        REFERENCES stocks(symbol)
        ON DELETE CASCADE,

    UNIQUE (symbol, alert_type, signal_date)
);


-- Index for retrieving alerts by stock and date
CREATE INDEX IF NOT EXISTS idx_alerts_symbol_date
ON alerts(symbol, signal_date);
