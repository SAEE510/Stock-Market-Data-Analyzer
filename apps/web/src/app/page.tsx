
"use client";

import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  Bell,
  BriefcaseBusiness,
  ChevronDown,
  LayoutDashboard,
  Menu,
  Search,
  Settings,
  TrendingUp,
  Wallet,
  X,
} from "lucide-react";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { useEffect, useState } from "react";

import {
  getStocks,
  getStockAnalysis,
  getPortfolioSummary,
  type Stock,
  type StockAnalysis,
  type PortfolioSummary,
} from "@/lib/api";

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Watchlist", icon: Activity },
  { label: "Portfolio", icon: BriefcaseBusiness },
  { label: "Alerts", icon: Bell },
];

const formatCurrency = (value: number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(value);

const formatNumber = (value: number) =>
  new Intl.NumberFormat("en-IN", {
    maximumFractionDigits: 2,
  }).format(value);

export default function Home() {
  const [activeNav, setActiveNav] = useState("Overview");
  const [mobileMenu, setMobileMenu] = useState(false);

  // Portfolio state
  const [portfolio, setPortfolio] =
    useState<PortfolioSummary | null>(null);

  const [portfolioLoading, setPortfolioLoading] =
    useState(true);

  const [portfolioError, setPortfolioError] =
    useState<string | null>(null);

  // Stock list state
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [stocksLoading, setStocksLoading] = useState(true);
  const [stocksError, setStocksError] = useState<string | null>(null);

  // Historical analysis state
  const [selectedSymbol, setSelectedSymbol] = useState("");
  const [analysisData, setAnalysisData] = useState<StockAnalysis[]>([]);
  const [analysisLoading, setAnalysisLoading] = useState(false);
  const [analysisError, setAnalysisError] = useState<string | null>(null);

  // Stock history for the watchlist
  const [stockHistory, setStockHistory] = useState<
    Record<string, StockAnalysis[]>
  >({});

  // Chart period
  const [chartPeriod, setChartPeriod] = useState("1M");

  // Fetch registered stocks
  useEffect(() => {
    async function loadStocks() {
      try {
        setStocksLoading(true);
        setStocksError(null);

        const response = await getStocks();

        setStocks(response.stocks);

        if (response.stocks.length > 0) {
          setSelectedSymbol((current) =>
            current || response.stocks[0].symbol
          );
        }
      } catch (error) {
        setStocksError(
          error instanceof Error
            ? error.message
            : "Unable to load stocks."
        );
      } finally {
        setStocksLoading(false);
      }
    }

    loadStocks();
  }, []);

  // Fetch portfolio summary
  useEffect(() => {
    async function loadPortfolio() {
      try {
        setPortfolioLoading(true);
        setPortfolioError(null);

        const response = await getPortfolioSummary(1);

        setPortfolio(response);
      } catch (error) {
        setPortfolio(null);

        setPortfolioError(
          error instanceof Error
            ? error.message
            : "Unable to load portfolio."
        );
      } finally {
        setPortfolioLoading(false);
      }
    }

    loadPortfolio();
  }, []);

  // Fetch historical data for all watchlist stocks
  useEffect(() => {
    if (stocks.length === 0) return;

    let cancelled = false;

    async function loadStockHistory() {
      const results = await Promise.all(
        stocks.map(async (stock) => {
          try {
            const response = await getStockAnalysis(stock.symbol);
            return [stock.symbol, response.analysis] as const;
          } catch {
            return [stock.symbol, []] as const;
          }
        })
      );

      if (!cancelled) {
        setStockHistory(Object.fromEntries(results));
      }
    }

    loadStockHistory();

    return () => {
      cancelled = true;
    };
  }, [stocks]);

  // Fetch historical analysis for the selected stock
  useEffect(() => {
    if (!selectedSymbol) return;

    let cancelled = false;

    async function loadAnalysis() {
      try {
        setAnalysisLoading(true);
        setAnalysisError(null);

        const response = await getStockAnalysis(selectedSymbol);

        if (!cancelled) {
          setAnalysisData(response.analysis);
        }
      } catch (error) {
        if (!cancelled) {
          setAnalysisData([]);
          setAnalysisError(
            error instanceof Error
              ? error.message
              : "Unable to load stock analysis."
          );
        }
      } finally {
        if (!cancelled) {
          setAnalysisLoading(false);
        }
      }
    }

    loadAnalysis();

    return () => {
      cancelled = true;
    };
  }, [selectedSymbol]);

  // Latest and previous stock records
  const latestRecord =
    analysisData.length > 0
      ? analysisData[analysisData.length - 1]
      : null;

  const previousRecord =
    analysisData.length > 1
      ? analysisData[analysisData.length - 2]
      : null;

  const dailyChange =
    latestRecord && previousRecord
      ? latestRecord.close - previousRecord.close
      : null;

  const dailyChangePercent =
    dailyChange !== null && previousRecord
      ? (dailyChange / previousRecord.close) * 100
      : null;

  // Select chart data according to the selected period
  const chartLimits: Record<string, number> = {
    "1W": 5,
    "1M": 22,
    "3M": 66,
    "6M": 132,
    "1Y": 252,
    ALL: analysisData.length,
  };

  const chartData = analysisData
    .slice(-chartLimits[chartPeriod])
    .map((record) => ({
      date: record.trade_date,
      close: record.close,
    }));

  // Get the latest stock record for the watchlist
  const getLatestStock = (symbol: string) => {
    const history = stockHistory[symbol] || [];
    return history.length > 0
      ? history[history.length - 1]
      : null;
  };

  const getPreviousStock = (symbol: string) => {
    const history = stockHistory[symbol] || [];
    return history.length > 1
      ? history[history.length - 2]
      : null;
  };

  const getStockChange = (symbol: string) => {
    const latest = getLatestStock(symbol);
    const previous = getPreviousStock(symbol);

    if (!latest || !previous || previous.close === 0) return null;

    return ((latest.close - previous.close) / previous.close) * 100;
  };

  const getSignalClass = (signal: string) => {
    const normalized = signal.toUpperCase();

    if (normalized.includes("BUY")) return "buy";
    if (normalized.includes("SELL")) return "sell";
    return "hold";
  };

  const portfolioProfit = portfolio?.total_profit_loss ?? 0;
  const portfolioIsProfitable = portfolioProfit >= 0;

  return (
    <div className="dashboard-shell">

      {/* Sidebar */}
      {mobileMenu && (
        <button
          className="sidebar-overlay"
          aria-label="Close navigation"
          onClick={() => setMobileMenu(false)}
        />
      )}

      <aside
        className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}
      >
        <div className="brand">
          <div className="brand-icon">
            <TrendingUp size={22} />
          </div>

          <div>
            <h2>Market Analyzer</h2>
            <span>STOCK INTELLIGENCE</span>
          </div>

          <button
            className="mobile-close"
            aria-label="Close menu"
            onClick={() => setMobileMenu(false)}
          >
            <X size={19} />
          </button>
        </div>

        <p className="nav-label">WORKSPACE</p>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.label}
                className={`nav-item ${
                  activeNav === item.label ? "active" : ""
                }`}
                onClick={() => {
                  setActiveNav(item.label);
                  setMobileMenu(false);
                }}
              >
                <Icon size={18} />
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <p className="nav-label">PREFERENCES</p>

          <button className="nav-item">
            <Settings size={18} />
            Settings
          </button>

          <div className="profile">
            <div className="avatar">SA</div>

            <div>
              <strong>Stock Analyzer</strong>
              <span>Demo workspace</span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="main-content">

        {/* Topbar */}
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              aria-label="Open menu"
              onClick={() => setMobileMenu(true)}
            >
              <Menu size={21} />
            </button>

            <div>
              <div className="breadcrumb">
                Workspace / <strong>{activeNav}</strong>
              </div>

              <h1>{activeNav}</h1>
            </div>
          </div>

          <div className="topbar-actions">
            <div className="market-status">
              <span className="status-dot" />
              Demo environment
            </div>

            <button
              className="icon-button"
              aria-label="Search"
            >
              <Search size={17} />
            </button>

            <button
              className="icon-button notification-button"
              aria-label="Notifications"
            >
              <Bell size={17} />
            </button>
          </div>
        </header>

        {/* Dashboard body */}
        <div className="dashboard-body">

          <section className="welcome-row">
            <div>
              <h2>Welcome to your dashboard</h2>
              <p>
                Monitor stocks, technical indicators and portfolio
                performance.
              </p>
            </div>

            <div className="date-chip">
              INDIAN MARKETS · DEMO DATA
            </div>
          </section>

          {/* Market banner */}
          <section className="market-banner">
            <div>
              <div className="banner-label">
                SELECTED STOCK SNAPSHOT
              </div>

              <h3>
                {selectedSymbol || "No stock selected"}
                {latestRecord && (
                  <span className="banner-value">
                    {formatCurrency(latestRecord.close)}
                  </span>
                )}
              </h3>

              <div className="banner-change">
                {dailyChange !== null && dailyChangePercent !== null ? (
                  <>
                    {dailyChange >= 0 ? (
                      <ArrowUpRight size={15} />
                    ) : (
                      <ArrowDownRight size={15} />
                    )}

                    {dailyChangePercent >= 0 ? "+" : ""}
                    {dailyChangePercent.toFixed(2)}%

                    <span>versus previous trading day</span>
                  </>
                ) : (
                  <span>Historical market data snapshot</span>
                )}
              </div>
            </div>

            <div className="banner-icon">
              <TrendingUp size={28} />
            </div>
          </section>

          {/* Portfolio summary */}
          <div className="section-heading">
            <div>
              <h2>Portfolio summary</h2>
              <p>
                {portfolio?.portfolio_name ||
                  "Your investment performance"}
              </p>
            </div>

            <div className="period-button">
              Portfolio ID: 1
              <ChevronDown size={15} />
            </div>
          </div>

          <section className="stats-grid">

            {/* Total portfolio value */}
            <div className="stat-card">
              <div className="stat-top">
                <span>Total portfolio value</span>
                <div className="stat-icon purple">
                  <Wallet size={17} />
                </div>
              </div>

              <h3>
                {portfolioLoading
                  ? "Loading..."
                  : portfolio
                    ? formatCurrency(portfolio.total_portfolio_value)
                    : "Unavailable"}
              </h3>

              <div className="stat-change neutral">
                Cash + current market value
              </div>
            </div>

            {/* Investment */}
            <div className="stat-card">
              <div className="stat-top">
                <span>Investment cost basis</span>
                <div className="stat-icon blue">
                  <BriefcaseBusiness size={17} />
                </div>
              </div>

              <h3>
                {portfolioLoading
                  ? "Loading..."
                  : portfolio
                    ? formatCurrency(portfolio.total_cost_basis)
                    : "Unavailable"}
              </h3>

              <div className="stat-change neutral">
                Cost of current holdings
              </div>
            </div>

            {/* Profit / loss */}
            <div className="stat-card">
              <div className="stat-top">
                <span>Overall profit / loss</span>
                <div className="stat-icon green">
                  <TrendingUp size={17} />
                </div>
              </div>

              <h3
                className={
                  portfolio && portfolioIsProfitable
                    ? "profit-value"
                    : ""
                }
              >
                {portfolioLoading
                  ? "Loading..."
                  : portfolio
                    ? `${portfolioIsProfitable ? "+" : ""}${formatCurrency(portfolioProfit)}`
                    : "Unavailable"}
              </h3>

              <div
                className={`stat-change ${
                  portfolio && portfolioIsProfitable
                    ? "positive"
                    : "neutral"
                }`}
              >
                {portfolio
                  ? "Realized + unrealized P/L"
                  : "Portfolio data unavailable"}
              </div>
            </div>

            {/* Active holdings */}
            <div className="stat-card">
              <div className="stat-top">
                <span>Active holdings</span>
                <div className="stat-icon orange">
                  <Activity size={17} />
                </div>
              </div>

              <h3>
                {portfolioLoading
                  ? "Loading..."
                  : portfolio
                    ? formatNumber(portfolio.holdings.length)
                    : "Unavailable"}
              </h3>

              <div className="stat-change neutral">
                Stocks currently held
              </div>
            </div>
          </section>

          {portfolioError && (
            <p className="chart-note">
              Portfolio API error: {portfolioError}
            </p>
          )}

          {/* Chart and technical signals */}
          <section className="content-grid">

            {/* Stock chart */}
            <div className="panel">
              <div className="panel-header">
                <div>
                  <h2>Stock price analysis</h2>
                  <p>Historical closing prices</p>
                </div>

                <select
                  value={selectedSymbol}
                  onChange={(event) =>
                    setSelectedSymbol(event.target.value)
                  }
                  aria-label="Select stock"
                  className="period-button"
                >
                  {stocks.map((stock) => (
                    <option
                      key={stock.symbol}
                      value={stock.symbol}
                    >
                      {stock.symbol}
                    </option>
                  ))}
                </select>
              </div>

              <div className="chart-summary">
                <strong>
                  {latestRecord
                    ? formatCurrency(latestRecord.close)
                    : "--"}
                </strong>

                {dailyChangePercent !== null && (
                  <span
                    style={{
                      color:
                        dailyChangePercent >= 0
                          ? "#67d6a0"
                          : "#ff8888",
                    }}
                  >
                    {dailyChangePercent >= 0 ? (
                      <ArrowUpRight size={14} />
                    ) : (
                      <ArrowDownRight size={14} />
                    )}

                    {dailyChangePercent >= 0 ? "+" : ""}
                    {dailyChangePercent.toFixed(2)}%
                  </span>
                )}
              </div>

              <div className="chart-periods">
                {["1W", "1M", "3M", "6M", "1Y", "ALL"].map(
                  (period) => (
                    <button
                      key={period}
                      className={
                        chartPeriod === period ? "selected" : ""
                      }
                      onClick={() => setChartPeriod(period)}
                    >
                      {period}
                    </button>
                  )
                )}
              </div>

              <div className="chart-container">
                {analysisLoading ? (
                  <p className="chart-note">
                    Loading historical data...
                  </p>
                ) : analysisError ? (
                  <p className="chart-note">
                    {analysisError}
                  </p>
                ) : chartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={chartData}>
                      <defs>
                        <linearGradient
                          id="stockGradient"
                          x1="0"
                          y1="0"
                          x2="0"
                          y2="1"
                        >
                          <stop
                            offset="0%"
                            stopColor="#9675ff"
                            stopOpacity={0.35}
                          />
                          <stop
                            offset="95%"
                            stopColor="#9675ff"
                            stopOpacity={0}
                          />
                        </linearGradient>
                      </defs>

                      <CartesianGrid
                        stroke="#283044"
                        strokeDasharray="3 3"
                        vertical={false}
                      />

                      <XAxis
                        dataKey="date"
                        stroke="#79849a"
                        tick={{ fontSize: 9 }}
                        tickLine={false}
                        axisLine={false}
                        minTickGap={25}
                      />

                      <YAxis
                        stroke="#79849a"
                        tick={{ fontSize: 9 }}
                        tickLine={false}
                        axisLine={false}
                        domain={["auto", "auto"]}
                        width={65}
                      />

                      <Tooltip
                        contentStyle={{
                          background: "#171e2c",
                          border: "1px solid #353d50",
                          borderRadius: "8px",
                          color: "#f1f3f9",
                          fontSize: "11px",
                        }}
                        formatter={(value) => [
                          formatCurrency(Number(value)),
                          "Closing price",
                        ]}
                      />

                      <Area
                        type="monotone"
                        dataKey="close"
                        stroke="#a78bfa"
                        strokeWidth={2}
                        fill="url(#stockGradient)"
                        dot={false}
                        activeDot={{ r: 4 }}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="chart-note">
                    {stocksLoading
                      ? "Loading stocks..."
                      : "No historical data available."}
                  </p>
                )}
              </div>

              <p className="chart-note">
                Source: Historical stock data from the project API.
                Not live market data.
              </p>
            </div>

            {/* Technical indicators */}
            <div className="panel signals-panel">
              <div className="panel-header">
                <div>
                  <h2>Technical indicators</h2>
                  <p>
                    {selectedSymbol || "Selected stock"} analysis
                  </p>
                </div>

                <Activity size={19} className="muted-icon" />
              </div>

              {analysisLoading ? (
                <p className="chart-note">
                  Loading indicators...
                </p>
              ) : latestRecord ? (
                <>
                  <div className="signal-row">
                    <div className="signal-symbol">RSI</div>

                    <div className="signal-info">
                      <strong>Relative Strength Index</strong>
                      <span>Momentum indicator</span>
                    </div>

                    <strong>
                      {latestRecord.rsi !== null
                        ? latestRecord.rsi.toFixed(2)
                        : "--"}
                    </strong>
                  </div>

                  <div className="signal-row">
                    <div className="signal-symbol">SMA</div>

                    <div className="signal-info">
                      <strong>Short moving average</strong>
                      <span>Trend indicator</span>
                    </div>

                    <strong>
                      {latestRecord.short_sma !== null
                        ? formatNumber(latestRecord.short_sma)
                        : "--"}
                    </strong>
                  </div>

                  <div className="signal-row">
                    <div className="signal-symbol">SMA</div>

                    <div className="signal-info">
                      <strong>Long moving average</strong>
                      <span>Trend indicator</span>
                    </div>

                    <strong>
                      {latestRecord.long_sma !== null
                        ? formatNumber(latestRecord.long_sma)
                        : "--"}
                    </strong>
                  </div>

                  <div className="signal-row">
                    <div className="signal-symbol">EMA</div>

                    <div className="signal-info">
                      <strong>Exponential moving average</strong>
                      <span>Trend indicator</span>
                    </div>

                    <strong>
                      {latestRecord.ema !== null
                        ? formatNumber(latestRecord.ema)
                        : "--"}
                    </strong>
                  </div>

                  <div className="signal-row">
                    <div className="signal-info">
                      <strong>Trading signal</strong>
                      <span>Latest calculated signal</span>
                    </div>

                    <span
                      className={`signal-badge ${getSignalClass(
                        latestRecord.signal
                      )}`}
                    >
                      {latestRecord.signal}
                    </span>
                  </div>

                  <div className="signal-footer">
                    Latest analysis date: {latestRecord.trade_date}
                  </div>
                </>
              ) : (
                <p className="chart-note">
                  {analysisError || "No indicator data available."}
                </p>
              )}
            </div>
          </section>

          {/* Watchlist */}
          <section className="panel watchlist-panel">
            <div className="panel-header">
              <div>
                <h2>Stock watchlist</h2>
                <p>
                  Registered stocks and latest historical prices
                </p>
              </div>

              <span className="view-all">
                {stocks.length} stocks
              </span>
            </div>

            {stocksError && (
              <p className="chart-note">
                Unable to load watchlist: {stocksError}
              </p>
            )}

            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>SYMBOL</th>
                    <th>COMPANY</th>
                    <th>LAST CLOSE</th>
                    <th>DAILY CHANGE</th>
                    <th>RSI</th>
                    <th>SIGNAL</th>
                    <th>DATE</th>
                  </tr>
                </thead>

                <tbody>
                  {stocksLoading ? (
                    <tr>
                      <td colSpan={7} className="muted-cell">
                        Loading stocks...
                      </td>
                    </tr>
                  ) : stocks.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="muted-cell">
                        No registered stocks found.
                      </td>
                    </tr>
                  ) : (
                    stocks.map((stock) => {
                      const latest = getLatestStock(stock.symbol);
                      const change = getStockChange(stock.symbol);

                      return (
                        <tr
                          key={stock.symbol}
                          onClick={() =>
                            setSelectedSymbol(stock.symbol)
                          }
                          style={{ cursor: "pointer" }}
                        >
                          <td>
                            <strong>{stock.symbol}</strong>
                          </td>

                          <td className="muted-cell">
                            {stock.company_name || "--"}
                          </td>

                          <td className="price-cell">
                            {latest
                              ? formatCurrency(latest.close)
                              : "--"}
                          </td>

                          <td
                            className={
                              change === null
                                ? "muted-cell"
                                : change >= 0
                                  ? "positive-cell"
                                  : "negative-cell"
                            }
                          >
                            {change !== null
                              ? `${change >= 0 ? "+" : ""}${change.toFixed(2)}%`
                              : "--"}
                          </td>

                          <td className="muted-cell">
                            {latest?.rsi !== null &&
                            latest?.rsi !== undefined
                              ? latest.rsi.toFixed(2)
                              : "--"}
                          </td>

                          <td>
                            {latest ? (
                              <span
                                className={`signal-badge ${getSignalClass(
                                  latest.signal
                                )}`}
                              >
                                {latest.signal}
                              </span>
                            ) : (
                              "--"
                            )}
                          </td>

                          <td className="muted-cell">
                            {latest?.trade_date || "--"}
                          </td>
                        </tr>
                      );
                    })
                  )}
                </tbody>
              </table>
            </div>
          </section>

          {/* Portfolio holdings */}
          <section className="panel watchlist-panel">
            <div className="panel-header">
              <div>
                <h2>Portfolio holdings</h2>
                <p>Current positions and market valuation</p>
              </div>

              <BriefcaseBusiness
                size={19}
                className="muted-icon"
              />
            </div>

            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>SYMBOL</th>
                    <th>QUANTITY</th>
                    <th>AVERAGE COST</th>
                    <th>CURRENT PRICE</th>
                    <th>COST BASIS</th>
                    <th>MARKET VALUE</th>
                    <th>UNREALIZED P/L</th>
                  </tr>
                </thead>

                <tbody>
                  {portfolioLoading ? (
                    <tr>
                      <td colSpan={7} className="muted-cell">
                        Loading portfolio holdings...
                      </td>
                    </tr>
                  ) : portfolioError ? (
                    <tr>
                      <td colSpan={7} className="muted-cell">
                        Unable to load holdings.
                      </td>
                    </tr>
                  ) : portfolio?.holdings.length ? (
                    portfolio.holdings.map((holding) => (
                      <tr key={holding.symbol}>
                        <td>
                          <strong>{holding.symbol}</strong>
                        </td>

                        <td>{formatNumber(holding.quantity)}</td>

                        <td>
                          {formatCurrency(holding.average_cost)}
                        </td>

                        <td>
                          {formatCurrency(holding.current_price)}
                        </td>

                        <td>
                          {formatCurrency(holding.cost_basis)}
                        </td>

                        <td>
                          {formatCurrency(holding.market_value)}
                        </td>

                        <td
                          className={
                            holding.unrealized_profit_loss >= 0
                              ? "positive-cell"
                              : "negative-cell"
                          }
                        >
                          {holding.unrealized_profit_loss >= 0
                            ? "+"
                            : ""}
                          {formatCurrency(
                            holding.unrealized_profit_loss
                          )}
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={7} className="muted-cell">
                        No active holdings in this portfolio.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            {portfolio && (
              <div className="chart-note">
                Available cash: {formatCurrency(portfolio.available_cash)}
              </div>
            )}
          </section>

          {/* Footer */}
          <footer className="footer">
            <span>
              Stock Market Data Analyzer · Demo environment
            </span>

            <span>
              Historical data only · Not financial advice
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}
