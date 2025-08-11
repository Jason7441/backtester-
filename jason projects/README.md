# Momentum Trading Backtester

A single-file web application for backtesting momentum trading strategies built with Streamlit.

## Features

- **Dark Theme**: Clean black background with white text
- **Interactive Charts**: Plotly charts showing price action with buy/sell signals
- **Performance Metrics**: Compare momentum strategy vs buy-and-hold
- **Real-time Data**: Uses yfinance to fetch current market data
- **Risk Analysis**: Includes volatility, Sharpe ratio, and maximum drawdown

## Installation & Setup

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   streamlit run momentum_backtester.py
   ```

3. **Open your browser** to `http://localhost:8501`

## How to Use

1. Enter a stock ticker (e.g., AAPL, SPY, TSLA) in the sidebar
2. Select time period and momentum lookback days
3. Click "Run Backtest" to analyze the strategy
4. View interactive charts and performance metrics

## Strategy Logic

- **Buy Signal**: Generated when current price > price N days ago (default 60 days)
- **Sell Signal**: Generated when current price ≤ price N days ago
- **Position**: Long-only strategy (holds stock when buy signal active, cash otherwise)
- **Benchmark**: Buy-and-hold strategy for comparison

## Sample Tickers

Popular tickers to test: AAPL, SPY, QQQ, TSLA, MSFT, GOOGL, AMZN, GLD, BTC-USD

## Technical Details

- **Data Source**: Yahoo Finance via yfinance
- **Framework**: Streamlit for web interface
- **Visualization**: Plotly for interactive charts
- **Analysis**: Pandas/NumPy for calculations