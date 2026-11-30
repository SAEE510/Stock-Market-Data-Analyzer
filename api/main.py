
"""Main FastAPI application for Stock Market Data Analyzer."""

import sqlite3
from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field

from db.database import get_connection
from db.operations import get_stock
from db.portfolio_operations import (
    add_portfolio_transaction,
    create_portfolio,
    get_portfolio,
    get_portfolio_transactions,
)
from src.analysis import analyze_stock
from src.portfolio import calculate_portfolio_summary


app = FastAPI(
    title="Stock Market Data Analyzer API",
    description=(
        "API for stock market data, technical analysis, "
        "backtesting, and portfolio management."
    ),
    version="1.0.0",
)

# -------------------------
# CORS configuration
# -------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------
# Request models
# -------------------------

class PortfolioCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    initial_cash: float = Field(ge=0, allow_inf_nan=False)
    currency: str = Field(default="INR", min_length=1, max_length=10)


class PortfolioTransactionRequest(BaseModel):
    symbol: str = Field(min_length=1)
    transaction_type: Literal["BUY", "SELL"]
    quantity: int = Field(gt=0)
    price: float = Field(gt=0, allow_inf_nan=False)
    transaction_date: date
    transaction_cost: float = Field(
        default=0,
        ge=0,
        allow_inf_nan=False,
    )


# -------------------------
# Basic endpoints
# -------------------------

@app.get("/")
def root():
    """Return basic API information."""

    return {
        "message": "Welcome to Stock Market Data Analyzer API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    """Check whether the API is running."""

    return {
        "status": "healthy",
        "service": "Stock Market Data Analyzer API",
    }


# -------------------------
# Stock endpoints
# -------------------------


@app.get("/stocks")
def list_stocks():
    """Return all stocks stored in the database."""

    conn = None

    try:
        conn = get_connection()

        rows = conn.execute(
            """
            SELECT
                symbol,
                company_name,
                exchange,
                currency,
                created_at
            FROM stocks
            ORDER BY symbol ASC
            """
        ).fetchall()

        columns = [
            "symbol",
            "company_name",
            "exchange",
            "currency",
            "created_at",
        ]

        stocks = [dict(zip(columns, row)) for row in rows]

        return {
            "count": len(stocks),
            "stocks": stocks,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve stocks: {error}",
        )

    finally:
        if conn is not None:
            conn.close()


@app.get("/stocks/{symbol}")
def get_stock_details(symbol: str):
    """Return information about one stock."""

    stock = get_stock(symbol)

    if stock is None:
        raise HTTPException(
            status_code=404,
            detail=f"Stock {symbol} was not found.",
        )

    return stock


@app.get("/stocks/{symbol}/analysis")
def stock_analysis(
    symbol: str,
    start_date: str | None = None,
    end_date: str | None = None,
    short_period: int = Query(default=20, ge=1),
    long_period: int = Query(default=50, ge=2),
    rsi_period: int = Query(default=14, ge=1),
):
    """Return stock prices, indicators, and trading signals."""

    try:
        result = analyze_stock(
            symbol,
            start_date=start_date,
            end_date=end_date,
            short_period=short_period,
            long_period=long_period,
            rsi_period=rsi_period,
        )

        records = result.astype(object).where(
            result.notna(), None
        ).to_dict(orient="records")

        return {
            "symbol": symbol.strip().upper(),
            "count": len(records),
            "analysis": records,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {error}",
        )


# -------------------------
# Portfolio endpoints
# -------------------------

@app.post("/portfolios", status_code=201)
def create_portfolio_endpoint(request: PortfolioCreateRequest):
    """Create a new portfolio."""

    try:
        portfolio_id = create_portfolio(
            name=request.name,
            initial_cash=request.initial_cash,
            currency=request.currency,
        )

        return {
            "message": "Portfolio created successfully.",
            "portfolio_id": portfolio_id,
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="A portfolio with that name already exists.",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.get("/portfolios/{portfolio_id}")
def get_portfolio_summary(
    portfolio_id: int = Path(gt=0),
):
    """Return portfolio details, holdings, and profit/loss."""

    try:
        summary = calculate_portfolio_summary(portfolio_id)

        # Convert the holdings DataFrame into JSON-compatible records.
        summary["holdings"] = summary["holdings"].to_dict(
            orient="records"
        )

        return jsonable_encoder(summary)

    except ValueError as error:
        status_code = (
            404 if "does not exist" in str(error).lower() else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=str(error),
        )


@app.get("/portfolios/{portfolio_id}/transactions")
def list_portfolio_transactions(
    portfolio_id: int = Path(gt=0),
):
    """Return all transactions for a portfolio."""

    portfolio = get_portfolio(portfolio_id)

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio does not exist.",
        )

    transactions = get_portfolio_transactions(portfolio_id)

    return {
        "portfolio_id": portfolio_id,
        "count": len(transactions),
        "transactions": transactions,
    }


@app.post(
    "/portfolios/{portfolio_id}/transactions",
    status_code=201,
)
def create_portfolio_transaction(
    request: PortfolioTransactionRequest,
    portfolio_id: int = Path(gt=0),
):
    """Record a BUY or SELL transaction in a portfolio."""

    try:
        transaction_id = add_portfolio_transaction(
            portfolio_id=portfolio_id,
            symbol=request.symbol,
            transaction_type=request.transaction_type,
            quantity=request.quantity,
            price=request.price,
            transaction_date=request.transaction_date.isoformat(),
            transaction_cost=request.transaction_cost,
        )

        return {
            "message": "Transaction recorded successfully.",
            "transaction_id": transaction_id,
            "portfolio_id": portfolio_id,
        }

    except ValueError as error:
        message = str(error)

        status_code = (
            404 if "does not exist" in message.lower() else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=message,
        )
