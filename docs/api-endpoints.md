
# API Endpoints

The Stock Market Data Analyzer provides a REST API built with FastAPI.

## Running the API

From the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --reload
```

Open the interactive API documentation:

- http://127.0.0.1:8000/docs

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/stocks` | List available stocks |
| GET | `/stocks/{symbol}` | Get stock information |
| GET | `/stocks/{symbol}/analysis` | Get stock indicators and signals |
| POST | `/portfolios` | Create a portfolio |
| GET | `/portfolios/{portfolio_id}` | Get portfolio summary |
| GET | `/portfolios/{portfolio_id}/transactions` | List portfolio transactions |
| POST | `/portfolios/{portfolio_id}/transactions` | Add a BUY or SELL transaction |

## Example Requests

### Create a portfolio

`POST /portfolios`

```json
{
  "name": "My Portfolio",
  "initial_cash": 100000,
  "currency": "INR"
}
```

### Add a BUY transaction

`POST /portfolios/1/transactions`

```json
{
  "symbol": "RELIANCE.NS",
  "transaction_type": "BUY",
  "quantity": 10,
  "price": 1300,
  "transaction_date": "2026-11-30",
  "transaction_cost": 13
}
```

### Get portfolio summary

`GET /portfolios/1`

Returns portfolio cash, holdings, market value, realized profit/loss, unrealized profit/loss, and total portfolio value.

## Validation and Error Handling

The API validates portfolio details and transactions.

Examples of rejected requests include:

- Invalid portfolio input.
- Duplicate portfolio names.
- Unknown stock symbols.
- Transactions for nonexistent portfolios.
- BUY transactions exceeding available cash.
- SELL transactions exceeding available shares.
- Invalid transaction quantities or prices.

## Testing

Run the API tests:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_api -v
```

Run the complete test suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
