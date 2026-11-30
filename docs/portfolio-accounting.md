\# Portfolio Accounting



\## Overview



The portfolio accounting module tracks investment portfolios, records stock transactions, and calculates portfolio performance.



It supports BUY and SELL transactions, cash balance tracking, stock holdings, and profit/loss calculations.



\## Database Tables



\### portfolios



Stores portfolio information:



\- Portfolio ID

\- Portfolio name

\- Initial cash balance

\- Currency

\- Creation timestamp



\### portfolio\_transactions



Stores the transaction ledger:



\- Portfolio ID

\- Stock symbol

\- Transaction type (BUY or SELL)

\- Quantity

\- Transaction price

\- Transaction cost

\- Transaction date



\## Main Features



\### 1. Portfolio Creation



The `create\_portfolio()` function creates a portfolio with an initial cash balance.



\### 2. Transaction Management



The `add\_portfolio\_transaction()` function records BUY and SELL transactions.



Validation includes:



\- Positive transaction quantity and price

\- Valid transaction type

\- Sufficient cash before buying

\- Sufficient stock quantity before selling

\- Chronological transaction entry

\- Existing portfolio and stock validation



\### 3. Portfolio Valuation



The `calculate\_portfolio\_summary()` function calculates:



\- Available cash

\- Current stock holdings

\- Weighted average purchase cost

\- Total cost basis

\- Current market value

\- Realized profit/loss

\- Unrealized profit/loss

\- Total portfolio value



When current prices are not supplied, the latest stored historical closing prices are used.



\## Accounting Method



The project uses the weighted average cost method.



Purchase transaction costs are included in the purchase cost basis.



Selling transaction costs are deducted from sale proceeds.



Realized profit/loss is calculated using the cost basis of shares sold.



Unrealized profit/loss is calculated using the market value of remaining shares.



\## Demonstration



A demonstration portfolio was created with:



\- Initial cash: ₹100,000

\- Stock: RELIANCE.NS

\- BUY: 10 shares at ₹1,300

\- SELL: 4 shares at ₹1,350

\- Transaction costs: 0.1%



The remaining six shares were valued using the latest stored market closing price.



\### Demonstration Results



| Metric | Value |

|---|---:|

| Available cash | ₹92,381.60 |

| Remaining shares | 6 |

| Cost basis | ₹7,807.80 |

| Market value | ₹8,300.40 |

| Realized profit/loss | ₹189.40 |

| Unrealized profit/loss | ₹492.60 |

| Total profit/loss | ₹682.00 |

| Total portfolio value | ₹100,682.00 |



These are illustrative software demonstration transactions, not actual investment recommendations or verified executed trades.



\## Automated Testing



The portfolio accounting implementation includes automated tests for:



\- Portfolio creation

\- BUY and SELL transactions

\- Insufficient cash validation

\- Insufficient shares validation

\- Weighted average cost

\- Realized profit/loss

\- Unrealized profit/loss

\- Portfolio valuation

\- Latest stored market price



The complete project test suite currently contains 65 passing tests.



\## Limitations



\- Uses floating-point arithmetic.

\- Does not yet support dividends or corporate actions.

\- Does not include tax calculations.

\- Uses weighted average cost accounting.

\- Does not connect directly to a brokerage account.



\## Financial Disclaimer



This project is developed for educational and software demonstration purposes only. It does not provide financial advice or investment recommendations.

