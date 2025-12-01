"""
Data fetching and validation utilities for Indian stock markets
Handles data retrieval from Yahoo Finance and other sources
"""

import yfinance as yf
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import requests
import json
from datetime import datetime, timedelta
import warnings
import sys
import os

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.utils.config import Config

warnings.filterwarnings('ignore')


class DataFetcher:
    """Data fetching and validation for Indian stock markets"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Popular Indian stocks database
        self.indian_stocks = {
            'TCS.NS': 'Tata Consultancy Services',
            'INFY.NS': 'Infosys Limited',
            'WIPRO.NS': 'Wipro Limited',
            'HCLTECH.NS': 'HCL Technologies',
            'TECHM.NS': 'Tech Mahindra',
            'HDFCBANK.NS': 'HDFC Bank',
            'ICICIBANK.NS': 'ICICI Bank',
            'SBIN.NS': 'State Bank of India',
            'AXISBANK.NS': 'Axis Bank',
            'KOTAKBANK.NS': 'Kotak Mahindra Bank',
            'RELIANCE.NS': 'Reliance Industries',
            'MARUTI.NS': 'Maruti Suzuki India',
            'TATAMOTORS.NS': 'Tata Motors',
            'BAJFINANCE.NS': 'Bajaj Finance',
            'ASIANPAINT.NS': 'Asian Paints',
            'TITAN.NS': 'Titan Company',
            'HINDUNILVR.NS': 'Hindustan Unilever',
            'ITC.NS': 'ITC Limited',
            'NESTLEIND.NS': 'Nestle India',
            'LT.NS': 'Larsen & Toubro',
            'SUNPHARMA.NS': 'Sun Pharmaceutical Industries',
            'DRREDDY.NS': 'Dr. Reddys Laboratories',
            'CIPLA.NS': 'Cipla Limited',
            'TATASTEEL.NS': 'Tata Steel',
            'JSWSTEEL.NS': 'JSW Steel',
            'HINDALCO.NS': 'Hindalco Industries',
            'ULTRACEMCO.NS': 'UltraTech Cement',
            'BHARTIARTL.NS': 'Bharti Airtel',
            'POWERGRID.NS': 'Power Grid Corporation',
            'NTPC.NS': 'NTPC Limited',
        }
    
    def validate_symbol(self, symbol: str) -> bool:
        """Validate if a stock symbol is valid"""
        try:
            if not symbol or len(symbol) < 2:
                return False
            
            # Ensure Indian stock format
            if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
                symbol = symbol + '.NS'
            
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            return bool(info and info.get('symbol'))
        except:
            return False
    
    def fetch_yahoo_data(self, symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
        """
        Fetch stock data from Yahoo Finance
        
        Args:
            symbol: Stock symbol (e.g., 'TCS.NS')
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            # Ensure Indian stock format
            if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
                symbol = symbol + '.NS'
            
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                print(f"No data found for {symbol}")
                return pd.DataFrame()
            
            # Clean data
            data = data.dropna()
            
            # Reset index to make Date a column
            data = data.reset_index()
            
            # Ensure we have required columns
            required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in data.columns for col in required_columns):
                print(f"Missing required columns for {symbol}")
                return pd.DataFrame()
            
            print(f"✓ Fetched {len(data)} data points for {symbol}")
            return data
            
        except Exception as e:
            print(f"Error fetching data for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def fetch_stock_info(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch stock information and metrics
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with stock information
        """
        try:
            # Ensure Indian stock format
            if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
                symbol = symbol + '.NS'
            
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            if not info:
                return self._get_fallback_info(symbol)
            
            return {
                'symbol': symbol,
                'company_name': info.get('longName', info.get('shortName', self.indian_stocks.get(symbol, symbol))),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'forward_pe': info.get('forwardPE', 'N/A'),
                'price_to_book': info.get('priceToBook', 'N/A'),
                'dividend_yield': info.get('dividendYield', 0),
                'beta': info.get('beta', 'N/A'),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', 0),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', 0),
                'average_volume': info.get('averageVolume', 0),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'currency': info.get('currency', 'INR'),
                'exchange': info.get('exchange', 'NSI'),
                'website': info.get('website', ''),
                'business_summary': info.get('longBusinessSummary', '')[:500] if info.get('longBusinessSummary') else ''
            }
            
        except Exception as e:
            print(f"Error fetching info for {symbol}: {str(e)}")
            return self._get_fallback_info(symbol)
    
    def _get_fallback_info(self, symbol: str) -> Dict[str, Any]:
        """Get fallback info when Yahoo Finance fails"""
        return {
            'symbol': symbol,
            'company_name': self.indian_stocks.get(symbol, symbol),
            'market_cap': 0,
            'pe_ratio': 'N/A',
            'forward_pe': 'N/A',
            'price_to_book': 'N/A',
            'dividend_yield': 0,
            'beta': 'N/A',
            'fifty_two_week_high': 0,
            'fifty_two_week_low': 0,
            'average_volume': 0,
            'sector': 'N/A',
            'industry': 'N/A',
            'currency': 'INR',
            'exchange': 'NSI',
            'website': '',
            'business_summary': ''
        }
    
    def get_popular_stocks(self) -> List[Dict[str, str]]:
        """Get list of popular Indian stocks"""
        popular_stocks = []
        
        sectors = {
            'TCS.NS': 'IT', 'INFY.NS': 'IT', 'WIPRO.NS': 'IT', 'HCLTECH.NS': 'IT', 'TECHM.NS': 'IT',
            'HDFCBANK.NS': 'Banking', 'ICICIBANK.NS': 'Banking', 'SBIN.NS': 'Banking', 'AXISBANK.NS': 'Banking', 'KOTAKBANK.NS': 'Banking',
            'RELIANCE.NS': 'Oil & Gas', 'ITC.NS': 'FMCG', 'HINDUNILVR.NS': 'FMCG', 'NESTLEIND.NS': 'FMCG',
            'MARUTI.NS': 'Auto', 'TATAMOTORS.NS': 'Auto', 'BAJFINANCE.NS': 'Financial Services',
            'ASIANPAINT.NS': 'Paints', 'TITAN.NS': 'Consumer Goods', 'LT.NS': 'Infrastructure'
        }
        
        for symbol, name in self.indian_stocks.items():
            popular_stocks.append({
                'symbol': symbol,
                'name': name,
                'sector': sectors.get(symbol, 'Other')
            })
        
        return popular_stocks
    
    def search_stocks(self, query: str, limit: int = 10) -> List[Dict[str, str]]:
        """
        Search for Indian stocks by name or symbol
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching stocks
        """
        popular_stocks = self.get_popular_stocks()
        query_lower = query.lower()
        
        matches = []
        
        for stock in popular_stocks:
            if (query_lower in stock['name'].lower() or 
                query_lower in stock['symbol'].lower().replace('.NS', '')):
                matches.append(stock)
                
                if len(matches) >= limit:
                    break
        
        return matches
    
    def get_market_status(self) -> Dict[str, Any]:
        """Get Indian market status"""
        try:
            import pytz
            
            # Get current time in IST
            ist = pytz.timezone('Asia/Kolkata')
            now_ist = datetime.now(ist)
            
            # Market hours: 9:15 AM to 3:30 PM IST
            market_open = now_ist.replace(hour=9, minute=15, second=0, microsecond=0)
            market_close = now_ist.replace(hour=15, minute=30, second=0, microsecond=0)
            
            is_market_hours = market_open <= now_ist <= market_close
            is_weekend = now_ist.weekday() >= 5
            
            if is_weekend:
                status = "Closed (Weekend)"
            elif is_market_hours:
                status = "Open"
            elif now_ist < market_open:
                status = "Pre-Market"
            else:
                status = "After Hours"
            
            return {
                'status': status,
                'is_open': is_market_hours and not is_weekend,
                'current_time': now_ist.strftime('%Y-%m-%d %H:%M:%S IST'),
                'market_open': market_open.strftime('%H:%M IST'),
                'market_close': market_close.strftime('%H:%M IST')
            }
            
        except Exception as e:
            return {
                'status': 'Unknown',
                'is_open': False,
                'error': str(e)
            }


# Utility functions for backward compatibility
def get_popular_stocks() -> List[Dict[str, str]]:
    """Get popular Indian stocks - backward compatibility function"""
    fetcher = DataFetcher()
    return fetcher.get_popular_stocks()


def fetch_stock_data(symbol: str, period: str = "6mo") -> pd.DataFrame:
    """Fetch stock data - backward compatibility function"""
    fetcher = DataFetcher()
    return fetcher.fetch_yahoo_data(symbol, period)


def fetch_stock_info(symbol: str) -> Dict[str, Any]:
    """Fetch stock info - backward compatibility function"""
    fetcher = DataFetcher()
    return fetcher.fetch_stock_info(symbol)
