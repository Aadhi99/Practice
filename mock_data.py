"""
Mock data generator for testing the stock analysis application when network access is restricted
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_mock_stock_data(symbol: str = "AAPL", period: str = "1y", interval: str = "1d") -> pd.DataFrame:
    """
    Generate realistic mock stock data for testing purposes
    
    Args:
        symbol: Stock symbol (for reference only)
        period: Time period (3mo, 6mo, 1y, 2y)
        interval: Data interval (1d, 1h, etc.)
    
    Returns:
        DataFrame with OHLCV data similar to yfinance format
    """
    
    # Determine number of days based on period
    period_days = {
        "5d": 5,
        "1mo": 30,
        "3mo": 90,
        "6mo": 180,
        "1y": 365,
        "2y": 730
    }
    
    days = period_days.get(period, 365)
    
    # Generate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    if interval == "1d":
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        # Remove weekends for stock data
        dates = dates[dates.dayofweek < 5]  # Monday=0, Sunday=6
    else:
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    n_points = len(dates)
    
    # Generate realistic stock price data with some trend and volatility
    np.random.seed(42)  # For reproducible results
    
    # Starting price
    base_price = 150.0 + np.random.normal(0, 20)
    
    # Generate price movements with trend and noise
    daily_returns = np.random.normal(0.0005, 0.02, n_points)  # Slight positive trend with 2% daily volatility
    
    # Add some occasional larger moves (earnings, news, etc.)
    for i in range(n_points):
        if np.random.random() < 0.05:  # 5% chance of significant move
            daily_returns[i] += np.random.normal(0, 0.05)  # Larger move
    
    # Calculate cumulative prices
    price_multipliers = np.cumprod(1 + daily_returns)
    close_prices = base_price * price_multipliers
    
    # Generate OHLC data
    highs = []
    lows = []
    opens = []
    volumes = []
    
    for i, close in enumerate(close_prices):
        if i == 0:
            open_price = base_price
        else:
            # Open is usually close to previous close with some gap
            gap = np.random.normal(0, 0.005)  # Small gap
            open_price = close_prices[i-1] * (1 + gap)
        
        # High and low based on intraday volatility
        intraday_vol = np.random.uniform(0.01, 0.03)  # 1-3% intraday range
        
        high = max(open_price, close) * (1 + np.random.uniform(0, intraday_vol))
        low = min(open_price, close) * (1 - np.random.uniform(0, intraday_vol))
        
        # Volume (higher volume on larger moves)
        base_volume = 50_000_000
        volume_multiplier = 1 + abs(daily_returns[i]) * 10  # Higher volume on big moves
        volume = int(base_volume * volume_multiplier * np.random.uniform(0.5, 1.5))
        
        opens.append(open_price)
        highs.append(high)
        lows.append(low)
        volumes.append(volume)
    
    # Create DataFrame
    data = pd.DataFrame({
        'Open': opens,
        'High': highs,
        'Low': lows,
        'Close': close_prices,
        'Volume': volumes
    }, index=dates)
    
    # Add some realistic patterns
    # Simulate a breakout pattern in recent data
    if len(data) > 20:
        # Add consolidation period
        consolidation_start = len(data) - 20
        consolidation_end = len(data) - 5
        
        # Make prices consolidate in a range
        base_consolidation_price = data.iloc[consolidation_start]['Close']
        for i in range(consolidation_start, consolidation_end):
            noise = np.random.normal(0, 0.01)
            data.iloc[i, data.columns.get_loc('Close')] = base_consolidation_price * (1 + noise)
            data.iloc[i, data.columns.get_loc('Open')] = base_consolidation_price * (1 + noise * 0.5)
            data.iloc[i, data.columns.get_loc('High')] = base_consolidation_price * (1 + abs(noise) + 0.01)
            data.iloc[i, data.columns.get_loc('Low')] = base_consolidation_price * (1 - abs(noise) - 0.01)
        
        # Add breakout in recent days
        breakout_multiplier = 1.05  # 5% breakout
        for i in range(consolidation_end, len(data)):
            data.iloc[i, data.columns.get_loc('Close')] *= breakout_multiplier
            data.iloc[i, data.columns.get_loc('Open')] *= breakout_multiplier
            data.iloc[i, data.columns.get_loc('High')] *= breakout_multiplier
            data.iloc[i, data.columns.get_loc('Low')] *= breakout_multiplier
            # Higher volume on breakout
            data.iloc[i, data.columns.get_loc('Volume')] *= 2
    
    return data

def create_mock_ticker(symbol: str = "AAPL"):
    """
    Create a mock ticker object that mimics yfinance.Ticker behavior
    """
    
    class MockTicker:
        def __init__(self, symbol):
            self.symbol = symbol
            
        def history(self, period="1y", interval="1d", **kwargs):
            return generate_mock_stock_data(self.symbol, period, interval)
        
        @property
        def info(self):
            return {
                'symbol': self.symbol,
                'shortName': f"{self.symbol} Inc.",
                'longName': f"{self.symbol} Corporation",
                'currentPrice': 150.0,
                'marketCap': 2500000000000,
                'sector': 'Technology',
                'industry': 'Consumer Electronics'
            }
    
    return MockTicker(symbol)

if __name__ == "__main__":
    # Test the mock data generation
    print("🧪 Testing mock data generation...")
    
    # Generate sample data
    data = generate_mock_stock_data("AAPL", "3mo", "1d")
    
    print(f"Generated {len(data)} data points")
    print(f"Date range: {data.index[0].date()} to {data.index[-1].date()}")
    print(f"Price range: ${data['Low'].min():.2f} - ${data['High'].max():.2f}")
    print(f"Latest close: ${data['Close'].iloc[-1]:.2f}")
    
    print("\nFirst 5 rows:")
    print(data.head())
    
    print("\nLast 5 rows:")
    print(data.tail())
    
    # Test mock ticker
    print("\n🎭 Testing mock ticker...")
    ticker = create_mock_ticker("AAPL")
    test_data = ticker.history(period="1mo")
    print(f"Mock ticker generated {len(test_data)} points")
    print(f"Mock info: {ticker.info}")
