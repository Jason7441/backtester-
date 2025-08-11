"""
Momentum Trading Backtester Web App
A single-file Streamlit application for backtesting momentum trading strategies
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings('ignore')

def apply_dark_theme():
    """Apply dark theme styling to the Streamlit app"""
    st.markdown("""
    <style>
    .stApp {
        background-color: #000000;
        color: #ffffff;
    }
    
    .main .block-container {
        background-color: #000000;
        color: #ffffff;
    }
    
    .stTextInput > div > div > input {
        background-color: #1a1a1a;
        color: #ffffff;
        border: 1px solid #333333;
    }
    
    .stButton > button {
        background-color: #1a1a1a;
        color: #ffffff;
        border: 1px solid #333333;
    }
    
    .stButton > button:hover {
        background-color: #333333;
        color: #ffffff;
    }
    
    .stMarkdown {
        color: #ffffff;
    }
    
    .stSelectbox > div > div > select {
        background-color: #1a1a1a;
        color: #ffffff;
        border: 1px solid #333333;
    }
    
    div[data-testid="metric-container"] {
        background-color: #1a1a1a;
        border: 1px solid #333333;
        padding: 15px;
        border-radius: 5px;
    }
    
    div[data-testid="metric-container"] > label {
        color: #ffffff !important;
    }
    
    div[data-testid="metric-container"] > div {
        color: #ffffff !important;
    }
    </style>
    """, unsafe_allow_html=True)

def fetch_stock_data(ticker, period="2y"):
    """
    Fetch historical stock data using yfinance
    
    Args:
        ticker (str): Stock ticker symbol
        period (str): Time period for data ('1y', '2y', '5y', etc.)
    
    Returns:
        pd.DataFrame: Stock data with Date, Close, and other OHLC data
    """
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period=period)
        
        if data.empty:
            return None
            
        # Reset index to make Date a column
        data.reset_index(inplace=True)
        return data
    except Exception as e:
        st.error(f"Error fetching data for {ticker}: {str(e)}")
        return None

def calculate_momentum_signals(data, lookback_period=60):
    """
    Calculate momentum buy/sell signals based on price comparison
    
    Args:
        data (pd.DataFrame): Stock price data
        lookback_period (int): Number of days to look back for momentum comparison
    
    Returns:
        pd.DataFrame: Data with momentum signals added
    """
    df = data.copy()
    
    # Calculate momentum signal: buy if current price > price 60 days ago
    df['Price_60_Days_Ago'] = df['Close'].shift(lookback_period)
    df['Momentum_Signal'] = np.where(df['Close'] > df['Price_60_Days_Ago'], 1, 0)
    
    # Identify signal changes for buy/sell markers
    df['Signal_Change'] = df['Momentum_Signal'].diff()
    df['Buy_Signal'] = df['Signal_Change'] == 1
    df['Sell_Signal'] = df['Signal_Change'] == -1
    
    return df

def calculate_strategy_returns(data):
    """
    Calculate returns for momentum strategy and buy-and-hold
    
    Args:
        data (pd.DataFrame): Data with momentum signals
    
    Returns:
        pd.DataFrame: Data with strategy returns calculated
    """
    df = data.copy()
    
    # Calculate daily returns
    df['Daily_Return'] = df['Close'].pct_change()
    
    # Momentum strategy returns: only get returns when signal is 1 (long position)
    df['Strategy_Daily_Return'] = df['Daily_Return'] * df['Momentum_Signal'].shift(1)
    
    # Buy and hold returns (always invested)
    df['BuyHold_Daily_Return'] = df['Daily_Return']
    
    # Calculate cumulative returns
    df['Strategy_Cumulative_Return'] = (1 + df['Strategy_Daily_Return'].fillna(0)).cumprod() - 1
    df['BuyHold_Cumulative_Return'] = (1 + df['BuyHold_Daily_Return'].fillna(0)).cumprod() - 1
    
    return df

def create_backtest_chart(data, ticker):
    """
    Create interactive Plotly chart showing price action and signals
    
    Args:
        data (pd.DataFrame): Processed data with signals and returns
        ticker (str): Stock ticker for chart title
    
    Returns:
        plotly.graph_objects.Figure: Interactive chart
    """
    # Create subplots
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=(f'{ticker} Price with Trading Signals', 'Cumulative Returns Comparison'),
        row_width=[0.3, 0.7]
    )
    
    # Top subplot: Price with buy/sell signals
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=data['Close'],
            mode='lines',
            name='Price',
            line=dict(color='white', width=2),
        ),
        row=1, col=1
    )
    
    # Add buy signals (green triangles)
    buy_signals = data[data['Buy_Signal'] == True]
    if not buy_signals.empty:
        fig.add_trace(
            go.Scatter(
                x=buy_signals['Date'],
                y=buy_signals['Close'],
                mode='markers',
                name='Buy Signal',
                marker=dict(
                    symbol='triangle-up',
                    color='lime',
                    size=10,
                    line=dict(width=1, color='white')
                ),
            ),
            row=1, col=1
        )
    
    # Add sell signals (red triangles)
    sell_signals = data[data['Sell_Signal'] == True]
    if not sell_signals.empty:
        fig.add_trace(
            go.Scatter(
                x=sell_signals['Date'],
                y=sell_signals['Close'],
                mode='markers',
                name='Sell Signal',
                marker=dict(
                    symbol='triangle-down',
                    color='red',
                    size=10,
                    line=dict(width=1, color='white')
                ),
            ),
            row=1, col=1
        )
    
    # Bottom subplot: Cumulative returns
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=data['Strategy_Cumulative_Return'] * 100,
            mode='lines',
            name='Momentum Strategy',
            line=dict(color='lime', width=2),
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=data['BuyHold_Cumulative_Return'] * 100,
            mode='lines',
            name='Buy & Hold',
            line=dict(color='orange', width=2),
        ),
        row=2, col=1
    )
    
    # Update layout for dark theme
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='black',
        plot_bgcolor='black',
        font=dict(color='white'),
        height=800,
        showlegend=True,
        legend=dict(
            bgcolor='rgba(0,0,0,0.8)',
            bordercolor='white',
            borderwidth=1
        )
    )
    
    # Update axes
    fig.update_xaxes(
        gridcolor='#333333',
        linecolor='white',
        tickcolor='white'
    )
    fig.update_yaxes(
        gridcolor='#333333',
        linecolor='white',
        tickcolor='white'
    )
    
    # Format y-axis for returns as percentage
    fig.update_yaxes(ticksuffix='%', row=2, col=1)
    
    return fig

def calculate_performance_metrics(data):
    """
    Calculate key performance metrics for both strategies
    
    Args:
        data (pd.DataFrame): Data with calculated returns
    
    Returns:
        dict: Performance metrics
    """
    # Final cumulative returns
    strategy_return = data['Strategy_Cumulative_Return'].iloc[-1] * 100
    buyhold_return = data['BuyHold_Cumulative_Return'].iloc[-1] * 100
    
    # Volatility (annualized standard deviation of daily returns)
    strategy_volatility = data['Strategy_Daily_Return'].std() * np.sqrt(252) * 100
    buyhold_volatility = data['BuyHold_Daily_Return'].std() * np.sqrt(252) * 100
    
    # Sharpe ratio (assuming risk-free rate of 2%)
    risk_free_rate = 0.02
    strategy_sharpe = (data['Strategy_Daily_Return'].mean() * 252 - risk_free_rate) / (data['Strategy_Daily_Return'].std() * np.sqrt(252))
    buyhold_sharpe = (data['BuyHold_Daily_Return'].mean() * 252 - risk_free_rate) / (data['BuyHold_Daily_Return'].std() * np.sqrt(252))
    
    # Maximum drawdown
    strategy_rolling_max = (1 + data['Strategy_Cumulative_Return']).cummax()
    strategy_drawdown = ((1 + data['Strategy_Cumulative_Return']) / strategy_rolling_max - 1) * 100
    strategy_max_drawdown = strategy_drawdown.min()
    
    buyhold_rolling_max = (1 + data['BuyHold_Cumulative_Return']).cummax()
    buyhold_drawdown = ((1 + data['BuyHold_Cumulative_Return']) / buyhold_rolling_max - 1) * 100
    buyhold_max_drawdown = buyhold_drawdown.min()
    
    return {
        'strategy_return': strategy_return,
        'buyhold_return': buyhold_return,
        'strategy_volatility': strategy_volatility,
        'buyhold_volatility': buyhold_volatility,
        'strategy_sharpe': strategy_sharpe,
        'buyhold_sharpe': buyhold_sharpe,
        'strategy_max_drawdown': strategy_max_drawdown,
        'buyhold_max_drawdown': buyhold_max_drawdown,
        'outperformance': strategy_return - buyhold_return
    }

def main():
    """Main Streamlit application"""
    
    # Apply dark theme
    apply_dark_theme()
    
    # App title
    st.title("🚀 Momentum Backtester")
    st.markdown("---")
    
    # Sidebar for inputs
    st.sidebar.header("📊 Backtest Parameters")
    
    # User inputs
    ticker = st.sidebar.text_input(
        "Stock Ticker", 
        value="AAPL", 
        help="Enter a stock ticker (e.g., AAPL, SPY, TSLA)"
    ).upper()
    
    period = st.sidebar.selectbox(
        "Time Period",
        options=["1y", "2y", "5y", "max"],
        index=1,
        help="Select the backtesting period"
    )
    
    lookback = st.sidebar.number_input(
        "Momentum Lookback Days",
        min_value=10,
        max_value=252,
        value=60,
        help="Number of days to look back for momentum comparison"
    )
    
    # Run backtest button
    if st.sidebar.button("🏃‍♂️ Run Backtest", type="primary"):
        if not ticker:
            st.error("Please enter a valid ticker symbol")
            return
        
        with st.spinner(f"Fetching data for {ticker} and running backtest..."):
            # Fetch data
            data = fetch_stock_data(ticker, period)
            
            if data is None or data.empty:
                st.error(f"Could not fetch data for ticker: {ticker}")
                return
            
            # Calculate signals and returns
            data = calculate_momentum_signals(data, lookback)
            data = calculate_strategy_returns(data)
            
            # Remove rows with insufficient data
            data = data.dropna()
            
            if data.empty:
                st.error("Insufficient data for analysis")
                return
            
            # Create and display chart
            chart = create_backtest_chart(data, ticker)
            st.plotly_chart(chart, use_container_width=True)
            
            # Calculate and display metrics
            metrics = calculate_performance_metrics(data)
            
            st.markdown("---")
            st.subheader("📈 Performance Summary")
            
            # Display metrics in columns
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Momentum Strategy Return",
                    f"{metrics['strategy_return']:.2f}%",
                    f"{metrics['outperformance']:+.2f}% vs B&H"
                )
                st.metric(
                    "Strategy Volatility",
                    f"{metrics['strategy_volatility']:.2f}%"
                )
                st.metric(
                    "Strategy Sharpe Ratio",
                    f"{metrics['strategy_sharpe']:.2f}"
                )
            
            with col2:
                st.metric(
                    "Buy & Hold Return",
                    f"{metrics['buyhold_return']:.2f}%"
                )
                st.metric(
                    "B&H Volatility",
                    f"{metrics['buyhold_volatility']:.2f}%"
                )
                st.metric(
                    "B&H Sharpe Ratio",
                    f"{metrics['buyhold_sharpe']:.2f}"
                )
            
            with col3:
                st.metric(
                    "Strategy Max Drawdown",
                    f"{metrics['strategy_max_drawdown']:.2f}%"
                )
                st.metric(
                    "B&H Max Drawdown",
                    f"{metrics['buyhold_max_drawdown']:.2f}%"
                )
                
                # Performance comparison
                if metrics['outperformance'] > 0:
                    st.success(f"✅ Strategy outperformed by {metrics['outperformance']:.2f}%")
                else:
                    st.error(f"❌ Strategy underperformed by {abs(metrics['outperformance']):.2f}%")
            
            # Strategy explanation
            st.markdown("---")
            st.subheader("📝 Strategy Details")
            st.markdown(f"""
            **Momentum Strategy Logic:**
            - **Buy Signal:** Generated when current price > price {lookback} days ago
            - **Sell Signal:** Generated when current price ≤ price {lookback} days ago
            - **Position:** Long only when buy signal is active, cash otherwise
            - **Benchmark:** Buy and hold strategy (always invested)
            
            **Key Insights:**
            - Total signals generated: {data['Signal_Change'].abs().sum():.0f}
            - Days in position: {data['Momentum_Signal'].sum():.0f} / {len(data):.0f} ({data['Momentum_Signal'].sum()/len(data)*100:.1f}%)
            - Analysis period: {data['Date'].min().strftime('%Y-%m-%d')} to {data['Date'].max().strftime('%Y-%m-%d')}
            """)
    
    else:
        # Show instructions when no backtest is running
        st.markdown("""
        ### Welcome to the Momentum Backtester! 👋
        
        This application allows you to backtest a simple momentum trading strategy against any stock or ETF.
        
        **How it works:**
        1. Enter a stock ticker (e.g., AAPL, SPY, TSLA) in the sidebar
        2. Choose your analysis period and momentum lookback days
        3. Click "Run Backtest" to see the results
        
        **Strategy Overview:**
        - **Buy** when current price > price N days ago
        - **Sell** when current price ≤ price N days ago  
        - Compare against simple buy & hold strategy
        
        **Features:**
        - Interactive charts with buy/sell signals
        - Performance metrics (returns, volatility, Sharpe ratio)
        - Risk analysis (maximum drawdown)
        - Visual comparison with benchmark
        
        *Ready to test your momentum strategy? Enter a ticker and click "Run Backtest"!*
        """)
        
        # Sample tickers
        st.markdown("### 💡 Popular Tickers to Try:")
        sample_tickers = ["AAPL", "SPY", "QQQ", "TSLA", "MSFT", "GOOGL", "AMZN", "GLD", "BTC-USD"]
        cols = st.columns(len(sample_tickers))
        for i, ticker in enumerate(sample_tickers):
            cols[i].code(ticker)

if __name__ == "__main__":
    # Configure page
    st.set_page_config(
        page_title="Momentum Backtester",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    main()