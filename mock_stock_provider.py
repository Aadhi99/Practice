"""
Mock Stock Data Provider for Testing
Provides realistic Indian stock data when real APIs are not accessible
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import random

class MockStockProvider:
    """Provides mock stock data for testing when APIs are unavailable"""
    
    def __init__(self):
        self.indian_stocks = {
            'TCS.NS': {'name': 'Tata Consultancy Services', 'sector': 'IT', 'base_price': 3500},
            'INFY.NS': {'name': 'Infosys Limited', 'sector': 'IT', 'base_price': 1450},
            'RELIANCE.NS': {'name': 'Reliance Industries', 'sector': 'Energy', 'base_price': 2400},
            'HDFCBANK.NS': {'name': 'HDFC Bank Limited', 'sector': 'Banking', 'base_price': 1600},
            'ICICIBANK.NS': {'name': 'ICICI Bank Limited', 'sector': 'Banking', 'base_price': 950},
            'SBIN.NS': {'name': 'State Bank of India', 'sector': 'Banking', 'base_price': 780},
            'BHARATELECTRON.NS': {'name': 'Bharat Electronics Limited', 'sector': 'Defence', 'base_price': 285},
            'BEL.NS': {'name': 'Bharat Electronics Limited', 'sector': 'Defence', 'base_price': 285},
            'WIPRO.NS': {'name': 'Wipro Limited', 'sector': 'IT', 'base_price': 425},
            'LT.NS': {'name': 'Larsen & Toubro Limited', 'sector': 'Construction', 'base_price': 3400},
            'ITC.NS': {'name': 'ITC Limited', 'sector': 'FMCG', 'base_price': 450},
            'HINDUNILVR.NS': {'name': 'Hindustan Unilever Limited', 'sector': 'FMCG', 'base_price': 2650},
            'MARUTI.NS': {'name': 'Maruti Suzuki India Limited', 'sector': 'Auto', 'base_price': 11200},
            'AXISBANK.NS': {'name': 'Axis Bank Limited', 'sector': 'Banking', 'base_price': 1050},
            'KOTAKBANK.NS': {'name': 'Kotak Mahindra Bank Limited', 'sector': 'Banking', 'base_price': 1750},
            'SUNPHARMA.NS': {'name': 'Sun Pharmaceutical Industries', 'sector': 'Pharma', 'base_price': 1680},
            'NTPC.NS': {'name': 'NTPC Limited', 'sector': 'Power', 'base_price': 350},
            'ONGC.NS': {'name': 'Oil and Natural Gas Corporation', 'sector': 'Energy', 'base_price': 240},
            'POWERGRID.NS': {'name': 'Power Grid Corporation', 'sector': 'Power', 'base_price': 285},
            'COALINDIA.NS': {'name': 'Coal India Limited', 'sector': 'Mining', 'base_price': 410}
        }
    
    def generate_historical_data(self, symbol: str, period: str = "6mo") -> Optional[pd.DataFrame]:
        """Generate realistic historical stock data"""
        
        # Normalize symbol
        symbol = symbol.upper()
        if not symbol.endswith('.NS'):
            if symbol in ['BEL', 'BHARATELECTRON']:
                symbol = 'BHARATELECTRON.NS'
            elif symbol in self.indian_stocks:
                symbol = symbol + '.NS'
            else:
                # Find by name similarity
                for stock_symbol, info in self.indian_stocks.items():
                    if symbol.lower() in info['name'].lower() or symbol.lower() in stock_symbol.lower():
                        symbol = stock_symbol
                        break
                else:
                    return None
        
        if symbol not in self.indian_stocks:
            return None
        
        stock_info = self.indian_stocks[symbol]
        base_price = stock_info['base_price']
        
        # Determine number of days based on period
        period_days = {
            '1mo': 30, '3mo': 90, '6mo': 180, 
            '1y': 365, '2y': 730, '5y': 1825, 'max': 1825
        }
        days = period_days.get(period, 180)
        
        # Generate dates
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Filter business days only
        dates = dates[dates.weekday < 5]  # Monday=0, Sunday=6
        
        # Generate realistic price data
        np.random.seed(hash(symbol) % 2**32)  # Consistent data for same symbol
        
        # Generate price walk
        returns = np.random.normal(0.0005, 0.02, len(dates))  # Slight upward bias
        
        # Add some volatility patterns
        for i in range(1, len(returns)):
            # Momentum effect
            if abs(returns[i-1]) > 0.03:
                returns[i] *= 0.7  # Mean reversion after big moves
            
            # Volatility clustering
            if abs(returns[i-1]) > 0.015:
                returns[i] *= 1.3
        
        # Calculate prices
        prices = [base_price]
        for ret in returns[1:]:
            new_price = prices[-1] * (1 + ret)
            prices.append(max(new_price, base_price * 0.5))  # Floor at 50% of base
        
        prices = np.array(prices)
        
        # Generate OHLC data
        data = []
        for i, date in enumerate(dates):
            close_price = prices[i]
            
            # Generate realistic OHLC
            daily_vol = abs(np.random.normal(0, 0.01))
            high = close_price * (1 + daily_vol + random.uniform(0, 0.005))
            low = close_price * (1 - daily_vol - random.uniform(0, 0.005))
            
            if i == 0:
                open_price = close_price
            else:
                # Open near previous close with some gap
                gap = np.random.normal(0, 0.003)
                open_price = prices[i-1] * (1 + gap)
            
            # Ensure OHLC consistency
            high = max(high, open_price, close_price)
            low = min(low, open_price, close_price)
            
            # Generate volume (higher volume on big moves)
            base_volume = random.uniform(100000, 500000)
            volume_multiplier = 1 + abs(returns[i]) * 10
            volume = int(base_volume * volume_multiplier)
            
            data.append({
                'Open': round(open_price, 2),
                'High': round(high, 2),
                'Low': round(low, 2),
                'Close': round(close_price, 2),
                'Volume': volume
            })
        
        # Create DataFrame
        df = pd.DataFrame(data, index=dates)
        
        # Add calculated fields
        df['Price_Change'] = df['Close'].pct_change()
        df['Volume_MA'] = df['Volume'].rolling(window=min(20, len(df))).mean()
        df['High_Low_Pct'] = (df['High'] - df['Low']) / df['Close'] * 100
        
        return df
    
    def get_stock_quote(self, symbol: str) -> Dict[str, Any]:
        """Generate realistic live quote data"""
        
        # Normalize symbol
        if symbol.upper() in ['BEL', 'BHARATELECTRON']:
            symbol = 'BHARATELECTRON.NS'
        elif not symbol.endswith('.NS'):
            symbol = symbol.upper() + '.NS'
        
        if symbol not in self.indian_stocks:
            return {'error': f'Stock {symbol} not found'}
        
        stock_info = self.indian_stocks[symbol]
        base_price = stock_info['base_price']
        
        # Generate current price with some randomness
        np.random.seed(int(datetime.now().timestamp()) % 1000)
        change_pct = np.random.normal(0, 0.015)  # Random daily change
        current_price = base_price * (1 + change_pct)
        
        previous_close = base_price
        change = current_price - previous_close
        
        # Generate day range
        day_high = current_price * (1 + abs(np.random.normal(0, 0.005)))
        day_low = current_price * (1 - abs(np.random.normal(0, 0.005)))
        
        return {
            'symbol': symbol,
            'name': stock_info['name'],
            'current_price': round(current_price, 2),
            'previous_close': round(previous_close, 2),
            'change': round(change, 2),
            'change_percent': round(change_pct * 100, 2),
            'open': round(current_price * (1 + np.random.normal(0, 0.002)), 2),
            'day_high': round(day_high, 2),
            'day_low': round(day_low, 2),
            'volume': random.randint(50000, 1000000),
            'market_cap': random.randint(10000, 500000),  # In crores
            'pe_ratio': round(random.uniform(15, 35), 2),
            'sector': stock_info['sector'],
            'exchange': 'NSE',
            'currency': 'INR',
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def search_stocks(self, query: str, limit: int = 20) -> list:
        """Search stocks by name or symbol"""
        results = []
        query_lower = query.lower()
        
        for symbol, info in self.indian_stocks.items():
            # Check if query matches symbol or name
            if (query_lower in symbol.lower() or 
                query_lower in info['name'].lower() or
                any(word in info['name'].lower() for word in query_lower.split())):
                
                results.append({
                    'symbol': symbol,
                    'name': info['name'],
                    'sector': info['sector'],
                    'exchange': 'NSE',
                    'source': 'Mock Data',
                    'currency': 'INR'
                })
        
        # Sort by relevance
        results.sort(key=lambda x: (
            0 if query_lower == x['symbol'].lower().replace('.ns', '') else
            1 if x['symbol'].lower().startswith(query_lower) else
            2 if query_lower in x['name'].lower() else 3
        ))
        
        return results[:limit]

# Test the mock provider
if __name__ == "__main__":
    provider = MockStockProvider()
    
    print("=== Testing Mock Stock Provider ===")
    
    # Test search
    print("\nSearching for 'BEL':")
    results = provider.search_stocks('BEL')
    for result in results:
        print(f"  {result['symbol']} - {result['name']}")
    
    # Test quote
    print(f"\nGetting quote for BEL:")
    quote = provider.get_stock_quote('BEL')
    if 'error' not in quote:
        print(f"  {quote['name']}: ₹{quote['current_price']} ({quote['change_percent']:+.2f}%)")
    
    # Test historical data
    print(f"\nGetting historical data for BEL:")
    data = provider.generate_historical_data('BEL', '3mo')
    if data is not None:
        print(f"  Generated {len(data)} days of data")
        print(f"  Latest close: ₹{data['Close'].iloc[-1]}")
        print(f"  Data range: {data.index[0].date()} to {data.index[-1].date()}")
