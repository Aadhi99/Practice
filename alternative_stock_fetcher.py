"""
Alternative Real-time Stock Data Fetcher
Bypasses SSL issues and uses multiple data sources for live stock data
"""

import requests
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import json
from datetime import datetime, timedelta
import warnings
import urllib3
import ssl
import os
import certifi

# Disable all SSL warnings
warnings.filterwarnings('ignore')
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context

class AlternativeStockFetcher:
    """Alternative stock data fetcher with SSL bypass"""
    
    def __init__(self):
        # Create session with SSL bypass
        self.session = requests.Session()
        self.session.verify = False
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Alternative APIs that don't require complex SSL
        self.apis = {
            'alphavantage': 'https://www.alphavantage.co/query',
            'finnhub': 'https://finnhub.io/api/v1',
            'yahoo_alternative': 'https://query1.finance.yahoo.com/v8/finance/chart',
            'marketstack': 'http://api.marketstack.com/v1/eod',  # HTTP endpoint
            'polygon': 'https://api.polygon.io/v2/aggs/ticker',
            'iex': 'https://cloud.iexapis.com/stable/stock'
        }
        
        # API keys (you would need to get free keys for production)
        self.api_keys = {
            'alphavantage': 'demo',  # Replace with actual key
            'finnhub': 'demo',       # Replace with actual key
            'marketstack': 'demo',   # Replace with actual key
            'polygon': 'demo',       # Replace with actual key
            'iex': 'demo'           # Replace with actual key
        }
        
        print("✅ Alternative stock fetcher initialized with SSL bypass")
    
    def get_live_quote_alternative(self, symbol: str) -> Dict[str, Any]:
        """Get live quote using alternative methods"""
        
        # Ensure .NS suffix for Indian stocks
        if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol_variations = [symbol + '.NS', symbol + '.BO', symbol]
        else:
            symbol_variations = [symbol]
        
        for try_symbol in symbol_variations:
            print(f"🔄 Trying alternative quote for: {try_symbol}")
            
            # Method 1: Direct Yahoo Finance alternative endpoint
            quote_data = self._get_yahoo_alternative_quote(try_symbol)
            if quote_data and 'error' not in quote_data:
                return quote_data
            
            # Method 2: Alpha Vantage (free tier available)
            quote_data = self._get_alphavantage_quote(try_symbol)
            if quote_data and 'error' not in quote_data:
                return quote_data
            
            # Method 3: FinnHub (free tier available)
            quote_data = self._get_finnhub_quote(try_symbol)
            if quote_data and 'error' not in quote_data:
                return quote_data
        
        return {'error': 'All alternative sources failed', 'symbol': symbol}
    
    def _get_yahoo_alternative_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get quote from Yahoo Finance alternative endpoint"""
        try:
            # Yahoo Finance alternative endpoint
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            
            params = {
                'region': 'IN',
                'lang': 'en-IN',
                'includePrePost': 'false',
                'interval': '1d',
                'range': '1d',
                'corsDomain': 'in.finance.yahoo.com',
                '.tsrc': 'finance'
            }
            
            response = self.session.get(url, params=params, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
                    result = data['chart']['result'][0]
                    meta = result.get('meta', {})
                    
                    current_price = meta.get('regularMarketPrice', 0)
                    previous_close = meta.get('previousClose', 0)
                    
                    if current_price > 0:
                        change = current_price - previous_close
                        change_pct = (change / previous_close * 100) if previous_close > 0 else 0
                        
                        return {
                            'symbol': symbol,
                            'name': meta.get('longName', meta.get('shortName', 'Unknown')),
                            'current_price': round(current_price, 2),
                            'previous_close': round(previous_close, 2),
                            'change': round(change, 2),
                            'change_percent': round(change_pct, 2),
                            'open': meta.get('regularMarketOpen', 0),
                            'day_high': meta.get('regularMarketDayHigh', 0),
                            'day_low': meta.get('regularMarketDayLow', 0),
                            'volume': meta.get('regularMarketVolume', 0),
                            'market_cap': meta.get('marketCap', 0),
                            'sector': 'Unknown',
                            'exchange': meta.get('exchangeName', 'NSE'),
                            'currency': meta.get('currency', 'INR'),
                            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                            'source': 'Yahoo Alternative'
                        }
            
        except Exception as e:
            print(f"Yahoo alternative error for {symbol}: {e}")
        
        return None
    
    def _get_alphavantage_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get quote from Alpha Vantage API"""
        try:
            # Remove .NS/.BO for Alpha Vantage
            clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
            
            url = self.apis['alphavantage']
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': clean_symbol,
                'apikey': self.api_keys['alphavantage']
            }
            
            response = self.session.get(url, params=params, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'Global Quote' in data:
                    quote = data['Global Quote']
                    
                    current_price = float(quote.get('05. price', 0))
                    previous_close = float(quote.get('08. previous close', 0))
                    
                    if current_price > 0:
                        change = float(quote.get('09. change', 0))
                        change_pct = float(quote.get('10. change percent', '0%').replace('%', ''))
                        
                        return {
                            'symbol': symbol,
                            'name': quote.get('01. symbol', 'Unknown'),
                            'current_price': round(current_price, 2),
                            'previous_close': round(previous_close, 2),
                            'change': round(change, 2),
                            'change_percent': round(change_pct, 2),
                            'open': float(quote.get('02. open', 0)),
                            'day_high': float(quote.get('03. high', 0)),
                            'day_low': float(quote.get('04. low', 0)),
                            'volume': int(quote.get('06. volume', 0)),
                            'market_cap': 0,
                            'sector': 'Unknown',
                            'exchange': 'NSE',
                            'currency': 'INR',
                            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                            'source': 'Alpha Vantage'
                        }
            
        except Exception as e:
            print(f"Alpha Vantage error for {symbol}: {e}")
        
        return None
    
    def _get_finnhub_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get quote from FinnHub API"""
        try:
            # Remove .NS/.BO for FinnHub
            clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
            
            url = f"{self.apis['finnhub']}/quote"
            params = {
                'symbol': clean_symbol,
                'token': self.api_keys['finnhub']
            }
            
            response = self.session.get(url, params=params, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                
                current_price = data.get('c', 0)  # Current price
                previous_close = data.get('pc', 0)  # Previous close
                
                if current_price > 0:
                    change = current_price - previous_close
                    change_pct = (change / previous_close * 100) if previous_close > 0 else 0
                    
                    return {
                        'symbol': symbol,
                        'name': clean_symbol,
                        'current_price': round(current_price, 2),
                        'previous_close': round(previous_close, 2),
                        'change': round(change, 2),
                        'change_percent': round(change_pct, 2),
                        'open': data.get('o', 0),
                        'day_high': data.get('h', 0),
                        'day_low': data.get('l', 0),
                        'volume': 0,
                        'market_cap': 0,
                        'sector': 'Unknown',
                        'exchange': 'NSE',
                        'currency': 'INR',
                        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'source': 'FinnHub'
                    }
            
        except Exception as e:
            print(f"FinnHub error for {symbol}: {e}")
        
        return None
    
    def get_historical_data_alternative(self, symbol: str, period: str = "6mo") -> Optional[pd.DataFrame]:
        """Get historical data using alternative methods"""
        
        symbol_variations = [symbol]
        if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol_variations = [symbol + '.NS', symbol + '.BO']
        
        for try_symbol in symbol_variations:
            print(f"🔄 Trying alternative historical data for: {try_symbol}")
            
            # Method 1: Yahoo alternative endpoint
            data = self._get_yahoo_alternative_historical(try_symbol, period)
            if data is not None and not data.empty:
                return data
            
            # Method 2: Alpha Vantage daily data
            data = self._get_alphavantage_historical(try_symbol, period)
            if data is not None and not data.empty:
                return data
        
        return None
    
    def _get_yahoo_alternative_historical(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """Get historical data from Yahoo alternative endpoint"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            
            # Convert period to Yahoo format
            yahoo_period = period
            if period == '1mo':
                yahoo_period = '1mo'
            elif period == '3mo':
                yahoo_period = '3mo'
            elif period == '6mo':
                yahoo_period = '6mo'
            elif period == '1y':
                yahoo_period = '1y'
            elif period == '2y':
                yahoo_period = '2y'
            else:
                yahoo_period = '6mo'
            
            params = {
                'region': 'IN',
                'lang': 'en-IN',
                'includePrePost': 'false',
                'interval': '1d',
                'range': yahoo_period,
                'corsDomain': 'in.finance.yahoo.com'
            }
            
            response = self.session.get(url, params=params, timeout=30, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
                    result = data['chart']['result'][0]
                    
                    timestamps = result.get('timestamp', [])
                    indicators = result.get('indicators', {})
                    
                    if 'quote' in indicators and timestamps:
                        quote_data = indicators['quote'][0]
                        
                        # Create DataFrame
                        df_data = {
                            'Open': quote_data.get('open', []),
                            'High': quote_data.get('high', []),
                            'Low': quote_data.get('low', []),
                            'Close': quote_data.get('close', []),
                            'Volume': quote_data.get('volume', [])
                        }
                        
                        # Convert timestamps to datetime
                        dates = [datetime.fromtimestamp(ts) for ts in timestamps]
                        
                        # Create DataFrame
                        df = pd.DataFrame(df_data, index=dates)
                        
                        # Remove rows with NaN values
                        df = df.dropna()
                        
                        if not df.empty:
                            # Add calculated fields
                            df['Price_Change'] = df['Close'].pct_change()
                            df['Volume_MA'] = df['Volume'].rolling(window=min(20, len(df))).mean()
                            df['High_Low_Pct'] = (df['High'] - df['Low']) / df['Close'] * 100
                            
                            print(f"✅ Yahoo alternative success: {len(df)} rows for {symbol}")
                            return df
            
        except Exception as e:
            print(f"Yahoo alternative historical error for {symbol}: {e}")
        
        return None
    
    def _get_alphavantage_historical(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """Get historical data from Alpha Vantage"""
        try:
            clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
            
            url = self.apis['alphavantage']
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': clean_symbol,
                'apikey': self.api_keys['alphavantage'],
                'outputsize': 'compact' if period in ['1mo', '3mo'] else 'full'
            }
            
            response = self.session.get(url, params=params, timeout=30, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'Time Series (Daily)' in data:
                    time_series = data['Time Series (Daily)']
                    
                    # Convert to DataFrame
                    df_data = []
                    for date_str, values in time_series.items():
                        df_data.append({
                            'Date': datetime.strptime(date_str, '%Y-%m-%d'),
                            'Open': float(values['1. open']),
                            'High': float(values['2. high']),
                            'Low': float(values['3. low']),
                            'Close': float(values['4. close']),
                            'Volume': int(values['5. volume'])
                        })
                    
                    if df_data:
                        df = pd.DataFrame(df_data)
                        df.set_index('Date', inplace=True)
                        df.sort_index(inplace=True)
                        
                        # Filter by period
                        end_date = datetime.now()
                        if period == '1mo':
                            start_date = end_date - timedelta(days=30)
                        elif period == '3mo':
                            start_date = end_date - timedelta(days=90)
                        elif period == '6mo':
                            start_date = end_date - timedelta(days=180)
                        elif period == '1y':
                            start_date = end_date - timedelta(days=365)
                        elif period == '2y':
                            start_date = end_date - timedelta(days=730)
                        else:
                            start_date = end_date - timedelta(days=180)
                        
                        df = df[df.index >= start_date]
                        
                        if not df.empty:
                            # Add calculated fields
                            df['Price_Change'] = df['Close'].pct_change()
                            df['Volume_MA'] = df['Volume'].rolling(window=min(20, len(df))).mean()
                            df['High_Low_Pct'] = (df['High'] - df['Low']) / df['Close'] * 100
                            
                            print(f"✅ Alpha Vantage success: {len(df)} rows for {symbol}")
                            return df
            
        except Exception as e:
            print(f"Alpha Vantage historical error for {symbol}: {e}")
        
        return None
    
    def search_stocks_alternative(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search stocks using alternative methods"""
        results = []
        
        # Method 1: Yahoo search alternative
        yahoo_results = self._search_yahoo_alternative(query, limit)
        results.extend(yahoo_results)
        
        # Method 2: Alpha Vantage search
        av_results = self._search_alphavantage(query, limit//2)
        results.extend(av_results)
        
        # Remove duplicates
        unique_results = []
        seen_symbols = set()
        
        for result in results:
            symbol = result.get('symbol', '')
            if symbol and symbol not in seen_symbols:
                unique_results.append(result)
                seen_symbols.add(symbol)
        
        return unique_results[:limit]
    
    def _search_yahoo_alternative(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search using Yahoo alternative endpoint"""
        try:
            url = "https://query1.finance.yahoo.com/v1/finance/search"
            params = {
                'q': query,
                'quotesCount': limit,
                'newsCount': 0,
                'listsCount': 0,
                'quotesQueryId': 'tss_match_phrase_query'
            }
            
            response = self.session.get(url, params=params, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('quotes', []):
                    symbol = item.get('symbol', '')
                    if '.NS' in symbol or '.BO' in symbol:  # Indian stocks
                        results.append({
                            'symbol': symbol,
                            'name': item.get('longname', item.get('shortname', '')),
                            'sector': item.get('sector', 'Unknown'),
                            'exchange': 'NSE' if '.NS' in symbol else 'BSE',
                            'source': 'Yahoo Alternative',
                            'currency': 'INR'
                        })
                
                return results
        
        except Exception as e:
            print(f"Yahoo alternative search error: {e}")
        
        return []
    
    def _search_alphavantage(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search using Alpha Vantage symbol search"""
        try:
            url = self.apis['alphavantage']
            params = {
                'function': 'SYMBOL_SEARCH',
                'keywords': query,
                'apikey': self.api_keys['alphavantage']
            }
            
            response = self.session.get(url, params=params, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('bestMatches', []):
                    symbol = item.get('1. symbol', '')
                    name = item.get('2. name', '')
                    
                    # Add .NS for Indian context
                    if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
                        symbol = symbol + '.NS'
                    
                    results.append({
                        'symbol': symbol,
                        'name': name,
                        'sector': 'Unknown',
                        'exchange': 'NSE',
                        'source': 'Alpha Vantage',
                        'currency': 'INR'
                    })
                
                return results[:limit]
        
        except Exception as e:
            print(f"Alpha Vantage search error: {e}")
        
        return []

# Test the alternative fetcher
if __name__ == "__main__":
    fetcher = AlternativeStockFetcher()
    
    print("=== Testing Alternative Stock Fetcher ===")
    
    # Test live quote
    print(f"\n=== Testing Live Quote ===")
    quote = fetcher.get_live_quote_alternative('TCS.NS')
    if 'error' not in quote:
        print(f"TCS: ₹{quote['current_price']} ({quote.get('change_percent', 0):+.2f}%) - Source: {quote.get('source', 'Unknown')}")
    else:
        print(f"Quote error: {quote['error']}")
    
    # Test historical data
    print(f"\n=== Testing Historical Data ===")
    data = fetcher.get_historical_data_alternative('TCS.NS', '1mo')
    if data is not None:
        print(f"Historical data: {len(data)} rows")
        print(f"Latest close: ₹{data['Close'].iloc[-1]:.2f}")
        print(f"Data range: {data.index[0].date()} to {data.index[-1].date()}")
    else:
        print("Historical data failed")
    
    # Test search
    print(f"\n=== Testing Search ===")
    results = fetcher.search_stocks_alternative('TCS', 3)
    for result in results:
        print(f"  {result['symbol']} - {result['name']} ({result['source']})")
