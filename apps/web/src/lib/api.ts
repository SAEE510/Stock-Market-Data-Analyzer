
const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export interface HealthResponse {
  status: string;
  service: string;
}

export interface Stock {
  symbol: string;
  company_name: string | null;
  exchange: string | null;
  currency: string | null;
  created_at: string | null;
}

export interface StocksResponse {
  count: number;
  stocks: Stock[];
}

async function apiRequest<T>(endpoint: string): Promise<T> {
  const response = await fetch(
    `${API_BASE_URL}${endpoint}`,
    {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
      cache: "no-store",
    }
  );

  if (!response.ok) {
    let message = `API request failed: ${response.status}`;

    try {
      const errorData = await response.json();
      message = errorData.detail || message;
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  return response.json() as Promise<T>;
}

export async function getHealth(): Promise<HealthResponse> {
  return apiRequest<HealthResponse>("/health");
}

export async function getStocks(): Promise<StocksResponse> {
  return apiRequest<StocksResponse>("/stocks");
}

export interface StockAnalysis {
  symbol: string;
  trade_date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  adj_close: number;
  volume: number;
  source: string;
  short_sma: number | null;
  long_sma: number | null;
  ema: number | null;
  rsi: number | null;
  signal: string;
}

export interface StockAnalysisResponse {
  symbol: string;
  count: number;
  analysis: StockAnalysis[];
}

export async function getStockAnalysis(
  symbol: string
): Promise<StockAnalysisResponse> {
  return apiRequest<StockAnalysisResponse>(
    `/stocks/${encodeURIComponent(symbol)}/analysis`
  );
}


export interface PortfolioHolding {
  symbol: string;
  quantity: number;
  average_cost: number;
  current_price: number;
  cost_basis: number;
  market_value: number;
  unrealized_profit_loss: number;
}

export interface PortfolioSummary {
  portfolio_id: number;
  portfolio_name: string;
  currency: string;
  initial_cash: number;
  available_cash: number;
  total_cost_basis: number;
  total_market_value: number;
  total_portfolio_value: number;
  realized_profit_loss: number;
  unrealized_profit_loss: number;
  total_profit_loss: number;
  holdings: PortfolioHolding[];
}

export interface PortfolioTransaction {
  id: number;
  portfolio_id: number;
  symbol: string;
  transaction_type: "BUY" | "SELL";
  quantity: number;
  price: number;
  transaction_cost: number;
  transaction_date: string;
  created_at: string;
}

export interface PortfolioTransactionsResponse {
  portfolio_id: number;
  count: number;
  transactions: PortfolioTransaction[];
}

export async function getPortfolioSummary(
  portfolioId: number
): Promise<PortfolioSummary> {
  return apiRequest<PortfolioSummary>(
    `/portfolios/${portfolioId}`
  );
}

export async function getPortfolioTransactions(
  portfolioId: number
): Promise<PortfolioTransactionsResponse> {
  return apiRequest<PortfolioTransactionsResponse>(
    `/portfolios/${portfolioId}/transactions`
  );
}
