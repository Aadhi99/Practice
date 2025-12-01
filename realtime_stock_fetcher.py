"""
Real-time API-based Stock Data Fetcher for Indian Markets
Uses multiple APIs to fetch live stock data and search functionality
"""

import requests
import pandas as pd
import numpy as np
import yfinance as yf
from typing import Dict, Any, Optional, List
import json
from datetime import datetime, timedelta
import warnings
import time
import ssl
import urllib3
from stock_broker_api import StockBrokerAPI  # Professional API with multiple sources

# Import mock provider as fallback
try:
    from mock_stock_provider import MockStockProvider
except ImportError:
    MockStockProvider = None

# Disable SSL warnings and verification
warnings.filterwarnings('ignore')
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Disable SSL verification for yfinance
try:
    ssl._create_default_https_context = ssl._create_unverified_context
except:
    pass

class RealTimeStockFetcher:
    """Real-time stock data fetcher using multiple APIs"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        # Disable SSL verification
        self.session.verify = False
        
        # API endpoints
        self.apis = {
            'nse_search': 'https://www.nseindia.com/api/search/autocomplete',
            'nse_quote': 'https://www.nseindia.com/api/quote-equity',
            'nse_historical': 'https://www.nseindia.com/api/historical/cm/equity',
            'yahoo_search': 'https://query1.finance.yahoo.com/v1/finance/search',
            'screener_search': 'https://www.screener.in/api/company/search/',
            'moneycontrol_search': 'https://www.moneycontrol.com/mccode/common/autosuggestion_solr.php'
        }
        
        # Common Indian stock symbols mapping
        self.symbol_mapping = {
            'BEL': 'BHARATELECTRON.NS',
            'BHEL': 'BHEL.NS', 
            'TCS': 'TCS.NS',
            'WIPRO': 'WIPRO.NS',
            'INFY': 'INFY.NS',
            'RELIANCE': 'RELIANCE.NS',
            'HDFC': 'HDFCBANK.NS',
            'SBI': 'SBIN.NS',
            'ITC': 'ITC.NS',
            'LT': 'LT.NS',
            'ONGC': 'ONGC.NS',
            'NTPC': 'NTPC.NS',
            'COALINDIA': 'COALINDIA.NS',
            'DRREDDY': 'DRREDDY.NS',
            'SUNPHARMA': 'SUNPHARMA.NS',
            'ICICI': 'ICICIBANK.NS',
            'AXIS': 'AXISBANK.NS',
            'KOTAK': 'KOTAKBANK.NS',
            'MARUTI': 'MARUTI.NS',
            'TATA': 'TATASTEEL.NS',
            'JSW': 'JSWSTEEL.NS',
            'BHARTI': 'BHARTIARTL.NS',
            'AIRTEL': 'BHARTIARTL.NS',
            'ADANI': 'ADANIENT.NS'
        }
        
        # Initialize NSE session
        self._init_nse_session()
        
        # Initialize professional stock broker API (primary source for real data)
        try:
            self.broker_api = StockBrokerAPI()
            print("✅ Professional Stock Broker API initialized")
        except Exception as e:
            print(f"⚠️ Broker API initialization failed: {e}")
            self.broker_api = None
        
        # Initialize mock provider as fallback
        if MockStockProvider:
            self.mock_provider = MockStockProvider()
            print("✅ Mock provider initialized as fallback")
        else:
            self.mock_provider = None
        
        # Initialize alternative fetcher for SSL bypass
        try:
            from alternative_stock_fetcher import AlternativeStockFetcher
            self.alternative_fetcher = AlternativeStockFetcher()
            print("✅ Alternative fetcher initialized for backup")
        except ImportError:
            self.alternative_fetcher = None
            print("⚠️ Alternative fetcher not available")
    
    def _init_nse_session(self):
        """Initialize NSE session with required cookies"""
        try:
            # Get NSE main page to set cookies
            response = self.session.get('https://www.nseindia.com/', timeout=10)
            if response.status_code == 200:
                print("✅ NSE session initialized")
        except Exception as e:
            print(f"⚠️ NSE session initialization failed: {e}")
    
    def search_stocks_realtime(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Search stocks using real-time APIs with comprehensive live search
        """
        results = []
        
        # Import and use live search engine
        try:
            from live_stock_search import LiveStockSearchEngine
            live_engine = LiveStockSearchEngine()
            live_results = live_engine.comprehensive_stock_search(query, limit)
            
            # Convert live search results to our format and get prices
            for result in live_results:
                symbol = result['symbol']
                try:
                    # Get live price for the stock
                    quote = self.get_live_stock_quote(symbol)
                    if quote and 'current_price' in quote:
                        results.append({
                            'symbol': symbol,
                            'name': result['name'],
                            'exchange': result.get('exchange', 'NSE'),
                            'price': quote.get('current_price', 0),
                            'change': quote.get('change', 0),
                            'change_percent': quote.get('change_percent', 0),
                            'source': f"Live Search + {quote.get('source', 'Real-time Price')}"
                        })
                    else:
                        # Even if no price, include the stock in results
                        results.append({
                            'symbol': symbol,
                            'name': result['name'],
                            'exchange': result.get('exchange', 'NSE'),
                            'price': 0,
                            'change': 0,
                            'change_percent': 0,
                            'source': 'Live Search (Price unavailable)'
                        })
                except Exception as e:
                    print(f"Warning: Could not get price for {symbol}: {e}")
                    # Still include the stock
                    results.append({
                        'symbol': symbol,
                        'name': result['name'],
                        'exchange': result.get('exchange', 'NSE'),
                        'price': 0,
                        'change': 0,
                        'change_percent': 0,
                        'source': 'Live Search'
                    })
            
            if results:
                print(f"✅ Live search found {len(results)} stocks for '{query}'")
                return results
                
        except Exception as e:
            print(f"❌ Live search engine error: {e}")
        
        # Fallback to existing methods if live search fails
        print(f"🔄 Using fallback search methods for '{query}'")
        
        # Method 1: Professional Broker API Search (BEST)
        if self.broker_api:
            print(f"🚀 Trying Professional Broker API search for: {query}")
            try:
                broker_results = self.broker_api.search_stocks(query, limit//2)
                if broker_results:
                    print(f"✅ Broker API search found {len(broker_results)} results")
                    # Convert to expected format
                    for result in broker_results:
                        results.append({
                            'symbol': result.get('symbol', ''),
                            'name': result.get('company_name', ''),
                            'exchange': 'NSE',
                            'price': result.get('price', 0),
                            'change': result.get('change', 0),
                            'change_percent': result.get('change_percent', 0),
                            'source': result.get('source', 'Broker API')
                        })
            except Exception as e:
                print(f"❌ Broker API search failed: {e}")
        
        # Method 2: Yahoo Finance Search
        yahoo_results = self._search_yahoo_finance(query, limit//4)
        results.extend(yahoo_results)
        
        # Method 3: NSE Search
        nse_results = self._search_nse(query, limit//4)
        results.extend(nse_results)
        
        # Method 4: Screener.in Search
        screener_results = self._search_screener(query, limit//4)
        results.extend(screener_results)
        
        # Method 5: Mock provider search as fallback
        if len(results) == 0 and self.mock_provider:
            print(f"🔄 Using mock provider search for: {query}")
            mock_results = self.mock_provider.search_stocks(query, limit)
            results.extend(mock_results)
        
        # Remove duplicates and sort by relevance
        unique_results = []
        seen_symbols = set()
        
        for result in results:
            symbol = result.get('symbol', '')
            if symbol and symbol not in seen_symbols:
                unique_results.append(result)
                seen_symbols.add(symbol)
        
        # Sort by relevance (exact matches first)
        query_lower = query.lower()
        unique_results.sort(key=lambda x: (
            0 if query_lower == x.get('symbol', '').lower().replace('.NS', '') else
            1 if x.get('symbol', '').lower().startswith(query_lower) else
            2 if query_lower in x.get('name', '').lower() else 3
        ))
        
        return unique_results[:limit]
    
    def _search_yahoo_finance(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search using Yahoo Finance API"""
        try:
            # Add .NS for Indian stocks if not present
            search_query = query if '.NS' in query else f"{query}.NS"
            
            params = {
                'q': search_query,
                'quotesCount': limit,
                'newsCount': 0,
                'listsCount': 0,
                'quotesQueryId': 'tss_match_phrase_query'
            }
            
            response = self.session.get(
                self.apis['yahoo_search'], 
                params=params, 
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('quotes', []):
                    symbol = item.get('symbol', '')
                    if '.NS' in symbol:  # Indian stocks
                        results.append({
                            'symbol': symbol,
                            'name': item.get('longname', item.get('shortname', '')),
                            'sector': item.get('sector', 'Unknown'),
                            'exchange': 'NSE',
                            'source': 'Yahoo Finance',
                            'market_cap': item.get('marketCap', 'N/A'),
                            'currency': 'INR'
                        })
                
                return results
        
        except Exception as e:
            print(f"Yahoo Finance search error: {e}")
        
        return []
    
    def _search_nse(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search using NSE API"""
        try:
            params = {'q': query}
            
            response = self.session.get(
                self.apis['nse_search'], 
                params=params, 
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('symbols', []):
                    if item.get('symbol_info', {}).get('activeSeries', []):
                        symbol = item.get('symbol', '') + '.NS'
                        results.append({
                            'symbol': symbol,
                            'name': item.get('symbol_info', {}).get('companyName', ''),
                            'sector': item.get('symbol_info', {}).get('industry', 'Unknown'),
                            'exchange': 'NSE',
                            'source': 'NSE',
                            'series': item.get('symbol_info', {}).get('activeSeries', []),
                            'currency': 'INR'
                        })
                
                return results[:limit]
        
        except Exception as e:
            print(f"NSE search error: {e}")
        
        return []
    
    def _search_screener(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search using Screener.in API"""
        try:
            params = {'q': query}
            
            response = self.session.get(
                f"{self.apis['screener_search']}", 
                params=params, 
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('results', []):
                    symbol = item.get('symbol', '') + '.NS'
                    results.append({
                        'symbol': symbol,
                        'name': item.get('name', ''),
                        'sector': item.get('sector', 'Unknown'),
                        'exchange': 'NSE',
                        'source': 'Screener',
                        'market_cap': item.get('market_cap', 'N/A'),
                        'currency': 'INR'
                    })
                
                return results[:limit]
        
        except Exception as e:
            print(f"Screener search error: {e}")
        
        return []
    
    def fetch_stock_data_enhanced(self, symbol: str, period: str = "6mo", interval: str = "1d") -> Optional[pd.DataFrame]:
        """
        Fetch stock data using multiple sources with fallbacks
        """
        print(f"🔍 Fetching data for: {symbol}")
        
        # Method 1: Try professional broker API first (BEST - real data)
        if self.broker_api:
            print(f"🚀 Trying Professional Broker API for historical data: {symbol}")
            try:
                broker_data = self.broker_api.get_historical_data_yahoo_direct(symbol, period)
                if broker_data is not None and not broker_data.empty:
                    print(f"✅ Broker API historical success: {len(broker_data)} rows")
                    return broker_data
            except Exception as e:
                print(f"❌ Broker API historical failed for {symbol}: {e}")
        
        # Method 2: Try alternative fetcher second (bypasses SSL issues)
        if self.alternative_fetcher:
            print(f"🚀 Trying alternative fetcher for {symbol}")
            alt_data = self.alternative_fetcher.get_historical_data_alternative(symbol, period)
            if alt_data is not None and not alt_data.empty:
                print(f"✅ Alternative fetcher success: {len(alt_data)} rows")
                return alt_data
        
        # Check if we have a mapping for this symbol
        original_symbol = symbol
        clean_symbol = symbol.replace('.NS', '').replace('.BO', '').upper()
        
        if clean_symbol in self.symbol_mapping:
            mapped_symbol = self.symbol_mapping[clean_symbol]
            print(f"📍 Found mapping: {clean_symbol} -> {mapped_symbol}")
            symbol = mapped_symbol
        elif not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol = symbol + '.NS'
        
        # Method 3: Try broker API with mapped symbol
        if self.broker_api and symbol != original_symbol:
            print(f"🚀 Trying Broker API with mapped symbol: {symbol}")
            try:
                broker_data = self.broker_api.get_historical_data_yahoo_direct(symbol, period)
                if broker_data is not None and not broker_data.empty:
                    print(f"✅ Broker API success with mapping: {len(broker_data)} rows")
                    return broker_data
            except Exception as e:
                print(f"❌ Broker API with mapping failed: {e}")
        
        # Method 4: Try alternative fetcher with mapped symbol
        if self.alternative_fetcher and symbol != original_symbol:
            print(f"🚀 Trying alternative fetcher with mapped symbol: {symbol}")
            alt_data = self.alternative_fetcher.get_historical_data_alternative(symbol, period)
            if alt_data is not None and not alt_data.empty:
                print(f"✅ Alternative fetcher success with mapping: {len(alt_data)} rows")
                return alt_data
        
        # Method 5: Original Yahoo Finance approach (will likely fail due to SSL)
        print(f"⚠️ Falling back to original Yahoo Finance methods")
        
        # List of variations to try
        symbol_variations = [
            symbol,  # Mapped or original with .NS
            original_symbol,  # Original as provided
            symbol.replace('.NS', '.BO'),  # BSE variant
            clean_symbol + '.NS',  # Clean + NS
            clean_symbol + '.BO',  # Clean + BO
            clean_symbol,  # Clean symbol only
        ]
        
        # Additional common variations for Bharat Electronics
        if clean_symbol == 'BEL':
            symbol_variations.extend([
                'BHARATELECTRON.NS',
                'BHARATELECTRON.BO', 
                'BEL.BO',
                'BHARATELEC.NS'
            ])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_variations = []
        for var in symbol_variations:
            if var not in seen:
                unique_variations.append(var)
                seen.add(var)
        
        print(f"📋 Trying Yahoo Finance variations: {unique_variations}")
        
        # Try each variation with original Yahoo Finance
        for try_symbol in unique_variations:
            print(f"🔄 Attempting Yahoo Finance: {try_symbol}")
            data = self._fetch_yahoo_data(try_symbol, period, interval)
            if data is not None and not data.empty:
                print(f"✅ Yahoo Finance success with: {try_symbol}")
                return data
            else:
                print(f"❌ Yahoo Finance failed with: {try_symbol}")
        
        print(f"💥 All real data attempts failed for {original_symbol}")
        
        # Fallback to mock provider if available
        if self.mock_provider:
            print(f"🔄 Trying mock provider for {original_symbol}")
            mock_data = self.mock_provider.generate_historical_data(original_symbol, period)
            if mock_data is not None:
                print(f"✅ Mock provider success for {original_symbol}")
                return mock_data
        
        return None
    
    def _fetch_yahoo_data(self, symbol: str, period: str, interval: str) -> Optional[pd.DataFrame]:
        """Fetch data from Yahoo Finance"""
        try:
            print(f"📊 Yahoo Finance: Fetching {symbol} for {period}")
            
            # Create ticker object
            stock = yf.Ticker(symbol)
            
            # Try different methods to get data
            try:
                # Method 1: Standard history call
                data = stock.history(period=period, interval=interval, timeout=30)
                print(f"📈 Method 1 result: {len(data) if not data.empty else 0} rows")
            except Exception as e1:
                print(f"⚠️ Method 1 failed: {e1}")
                try:
                    # Method 2: With different parameters
                    data = stock.history(period=period, timeout=20, prepost=False, auto_adjust=True, back_adjust=False, progress=False)
                    print(f"📈 Method 2 result: {len(data) if not data.empty else 0} rows")
                except Exception as e2:
                    print(f"⚠️ Method 2 failed: {e2}")
                    try:
                        # Method 3: Get recent data if period fails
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
                            start_date = end_date - timedelta(days=180)  # Default 6 months
                        
                        data = stock.history(start=start_date, end=end_date, timeout=20)
                        print(f"📈 Method 3 result: {len(data) if not data.empty else 0} rows")
                    except Exception as e3:
                        print(f"⚠️ Method 3 failed: {e3}")
                        return None
            
            if not data.empty:
                print(f"✅ Successfully fetched {len(data)} rows for {symbol}")
                
                # Ensure we have the basic OHLCV columns
                required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
                missing_columns = [col for col in required_columns if col not in data.columns]
                
                if missing_columns:
                    print(f"⚠️ Missing columns: {missing_columns}")
                    return None
                
                # Add some additional calculated fields
                try:
                    data['Price_Change'] = data['Close'].pct_change()
                    data['Volume_MA'] = data['Volume'].rolling(window=min(20, len(data))).mean()
                    data['High_Low_Pct'] = (data['High'] - data['Low']) / data['Close'] * 100
                    print(f"➕ Added calculated fields")
                except Exception as calc_error:
                    print(f"⚠️ Error adding calculated fields: {calc_error}")
                
                # Validate data quality
                if len(data) < 10:
                    print(f"⚠️ Insufficient data: only {len(data)} rows")
                    
                return data
            else:
                print(f"❌ Empty data returned for {symbol}")
                return None
        
        except Exception as e:
            print(f"💥 Yahoo Finance data fetch error for {symbol}: {e}")
            return None
    
    def get_live_stock_quote(self, symbol: str) -> Dict[str, Any]:
        """
        Get live stock quote with comprehensive data including day high/low and market cap
        """
        print(f"🔍 Getting live quote for: {symbol}")
        
        # Ensure symbol has .NS suffix for Indian stocks
        if not symbol.endswith(('.NS', '.BO')):
            symbol = f"{symbol}.NS"
        
        # Method 1: Try Yahoo Finance direct with comprehensive data
        try:
            import yfinance as yf
            import ssl
            import urllib3
            
            # Disable SSL warnings
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            ssl._create_default_https_context = ssl._create_unverified_context
            
            # Create ticker
            ticker = yf.Ticker(symbol)
            
            # Get info and recent history
            info = ticker.info
            hist = ticker.history(period="2d", interval="1m")
            
            if info and len(hist) > 0:
                current_price = hist['Close'].iloc[-1] if not hist.empty else info.get('currentPrice', 0)
                prev_close = info.get('previousClose', current_price)
                
                # Calculate change
                change = current_price - prev_close
                change_percent = (change / prev_close * 100) if prev_close > 0 else 0
                
                # Get day high/low from both info and history
                day_high = info.get('dayHigh', 0)
                day_low = info.get('dayLow', 0)
                
                # If day high/low not in info, get from today's history
                if day_high == 0 or day_low == 0:
                    if not hist.empty:
                        day_high = max(day_high, hist['High'].max())
                        day_low = min(day_low, hist['Low'].min()) if day_low > 0 else hist['Low'].min()
                
                # Get market cap and format properly
                market_cap = info.get('marketCap', None)
                
                quote_data = {
                    'symbol': symbol,
                    'current_price': float(current_price) if current_price else 0,
                    'change': float(change),
                    'change_percent': float(change_percent),
                    'day_high': float(day_high) if day_high else 0,
                    'day_low': float(day_low) if day_low else 0,
                    'volume': int(info.get('volume', hist['Volume'].sum() if not hist.empty else 0)),
                    'market_cap': market_cap,
                    'previous_close': float(prev_close),
                    'open': float(info.get('open', hist['Open'].iloc[0] if not hist.empty else current_price)),
                    'fifty_two_week_high': float(info.get('fiftyTwoWeekHigh', 0)),
                    'fifty_two_week_low': float(info.get('fiftyTwoWeekLow', 0)),
                    'pe_ratio': info.get('trailingPE', None),
                    'dividend_yield': info.get('dividendYield', None),
                    'source': 'Yahoo Finance Direct'
                }
                
                print(f"✅ Yahoo Direct success: {symbol} = ₹{current_price:.2f}")
                print(f"  Day High: ₹{quote_data['day_high']:.2f}, Day Low: ₹{quote_data['day_low']:.2f}")
                print(f"  Volume: {quote_data['volume']:,}, Market Cap: {quote_data['market_cap']}")
                
                return quote_data
                
        except Exception as e:
            print(f"❌ Yahoo Finance error for {symbol}: {e}")
        
        # Method 2: Try professional broker API 
        if self.broker_api:
            print(f"🚀 Trying Professional Broker API for: {symbol}")
            try:
                broker_quote = self.broker_api.get_live_quote_with_fallbacks(symbol)
                if broker_quote and broker_quote.get('price', 0) > 0:
                    print(f"✅ Broker API success: {broker_quote['symbol']} = ₹{broker_quote['price']} from {broker_quote['source']}")
                    # Convert to expected format
                    return {
                        'symbol': broker_quote.get('symbol', symbol),
                        'name': broker_quote.get('company_name', symbol),
                        'current_price': broker_quote.get('price', 0),
                        'previous_close': 0,  # Broker API doesn't provide this
                        'open': 0,
                        'day_high': broker_quote.get('day_high', 0),
                        'day_low': broker_quote.get('day_low', 0),
                        'volume': broker_quote.get('volume', 0),
                        'market_cap': broker_quote.get('market_cap', 0),
                        'pe_ratio': 'N/A',
                        'dividend_yield': 'N/A',
                        'sector': 'Unknown',
                        'industry': 'Unknown',
                        'exchange': 'NSE',
                        'currency': broker_quote.get('currency', 'INR'),
                        'change': broker_quote.get('change', 0),
                        'change_percent': broker_quote.get('change_percent', 0),
                        'last_updated': broker_quote.get('last_updated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                        'source': broker_quote.get('source', 'Professional Broker API')
                    }
            except Exception as e:
                print(f"❌ Broker API error for {symbol}: {e}")
        
        # Method 3: Try alternative fetcher (SSL bypass)
        if self.alternative_fetcher:
            print(f"🚀 Trying alternative fetcher for live quote: {symbol}")
            alt_quote = self.alternative_fetcher.get_live_quote_alternative(symbol)
            if alt_quote and alt_quote.get('price') is not None:
                print(f"✅ Alternative fetcher live quote success: {alt_quote}")
                # Convert to expected format
                return {
                    'symbol': alt_quote.get('symbol', symbol),
                    'name': alt_quote.get('company_name', symbol),
                    'current_price': alt_quote.get('price', 0),
                    'previous_close': 0,  # Alternative fetcher doesn't provide this
                    'open': 0,
                    'day_high': 0,
                    'day_low': 0,
                    'volume': alt_quote.get('volume', 0),
                    'market_cap': alt_quote.get('market_cap', 0),
                    'pe_ratio': 'N/A',
                    'dividend_yield': 'N/A',
                    'sector': 'Unknown',
                    'industry': 'Unknown',
                    'exchange': 'NSE',
                    'currency': alt_quote.get('currency', 'INR'),
                    'change': alt_quote.get('change', 0),
                    'change_percent': alt_quote.get('change_percent', 0),
                    'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'source': alt_quote.get('source', 'Alternative API')
                }
        
        # Method 3: Original Yahoo Finance approach (will likely fail due to SSL)
        try:
            if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
                symbol = symbol + '.NS'
            
            print(f"⚠️ Trying original Yahoo Finance for: {symbol}")
            # Try Yahoo Finance first
            stock = yf.Ticker(symbol)
            info = stock.info
            
            # Get current price from recent data
            hist = stock.history(period='2d', interval='1m')
            
            current_data = {
                'symbol': symbol,
                'name': info.get('longName', info.get('shortName', 'Unknown')),
                'current_price': info.get('currentPrice', 0),
                'previous_close': info.get('previousClose', 0),
                'open': info.get('open', 0),
                'day_high': info.get('dayHigh', 0),
                'day_low': info.get('dayLow', 0),
                'volume': info.get('volume', 0),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'dividend_yield': info.get('dividendYield', 'N/A'),
                'sector': info.get('sector', 'Unknown'),
                'industry': info.get('industry', 'Unknown'),
                'exchange': info.get('exchange', 'NSE'),
                'currency': info.get('currency', 'INR'),
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'source': 'Yahoo Finance'
            }
            
            # Calculate change and change percentage
            if current_data['current_price'] and current_data['previous_close']:
                change = current_data['current_price'] - current_data['previous_close']
                change_pct = (change / current_data['previous_close']) * 100
                current_data['change'] = change
                current_data['change_percent'] = change_pct
            
            # Check if we got valid data
            if current_data['current_price'] == 0:
                print(f"❌ Yahoo Finance failed to get price for {symbol}")
                raise Exception("No price data from Yahoo Finance")
            
            print(f"✅ Yahoo Finance success: {current_data}")
            return current_data
        
        except Exception as e:
            print(f"❌ Error fetching live quote from Yahoo Finance for {symbol}: {e}")
            
            # Method 4: Fallback to mock provider
            if self.mock_provider:
                print(f"🔄 Using mock provider for live quote: {symbol}")
                mock_quote = self.mock_provider.get_stock_quote(symbol)
                if mock_quote:
                    # Convert mock format to expected format
                    return {
                        'symbol': mock_quote.get('symbol', symbol),
                        'name': mock_quote.get('company_name', symbol),
                        'current_price': mock_quote.get('price', 0),
                        'previous_close': 0,
                        'open': 0,
                        'day_high': 0,
                        'day_low': 0,
                        'volume': mock_quote.get('volume', 0),
                        'market_cap': mock_quote.get('market_cap', 0),
                        'pe_ratio': 'N/A',
                        'dividend_yield': 'N/A',
                        'sector': 'Unknown',
                        'industry': 'Unknown',
                        'exchange': 'NSE',
                        'currency': mock_quote.get('currency', 'INR'),
                        'change': mock_quote.get('change', 0),
                        'change_percent': mock_quote.get('change_percent', 0),
                        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'source': mock_quote.get('source', 'Mock Data')
                    }
            
            return {'error': str(e), 'symbol': symbol}
    
    def get_market_movers(self, mover_type: str = 'gainers', limit: int = 10) -> List[Dict[str, Any]]:
        """Get market movers (gainers, losers, most active)"""
        popular_stocks = [
            'TCS.NS', 'INFY.NS', 'RELIANCE.NS', 'HDFCBANK.NS', 'ICICIBANK.NS',
            'WIPRO.NS', 'SBIN.NS', 'ITC.NS', 'HINDUNILVR.NS', 'MARUTI.NS',
            'BAJFINANCE.NS', 'ASIANPAINT.NS', 'LT.NS', 'SUNPHARMA.NS', 'AXISBANK.NS',
            'TITAN.NS', 'NESTLEIND.NS', 'KOTAKBANK.NS', 'BRITANNIA.NS', 'DRREDDY.NS'
        ]
        
        movers = []
        
        for symbol in popular_stocks:
            try:
                quote = self.get_live_stock_quote(symbol)
                if 'error' not in quote and quote.get('change_percent'):
                    movers.append(quote)
            except:
                continue
        
        # Sort based on mover type
        if mover_type == 'gainers':
            movers.sort(key=lambda x: x.get('change_percent', 0), reverse=True)
        elif mover_type == 'losers':
            movers.sort(key=lambda x: x.get('change_percent', 0))
        elif mover_type == 'active':
            movers.sort(key=lambda x: x.get('volume', 0), reverse=True)
        
        return movers[:limit]
    
    def get_sector_performance(self) -> Dict[str, Any]:
        """Get sector-wise performance"""
        sector_stocks = {
            'IT': ['TCS.NS', 'INFY.NS', 'WIPRO.NS', 'HCLTECH.NS', 'TECHM.NS'],
            'Banking': ['HDFCBANK.NS', 'ICICIBANK.NS', 'SBIN.NS', 'AXISBANK.NS', 'KOTAKBANK.NS'],
            'Auto': ['MARUTI.NS', 'TATAMOTORS.NS', 'M&M.NS', 'BAJAJ-AUTO.NS', 'HEROMOTOCO.NS'],
            'Pharma': ['SUNPHARMA.NS', 'DRREDDY.NS', 'CIPLA.NS', 'BIOCON.NS', 'LUPIN.NS'],
            'FMCG': ['ITC.NS', 'HINDUNILVR.NS', 'NESTLEIND.NS', 'BRITANNIA.NS', 'DABUR.NS']
        }
        
        sector_performance = {}
        
        for sector, stocks in sector_stocks.items():
            sector_changes = []
            
            for stock in stocks:
                try:
                    quote = self.get_live_stock_quote(stock)
                    if 'error' not in quote and quote.get('change_percent'):
                        sector_changes.append(quote['change_percent'])
                except:
                    continue
            
            if sector_changes:
                sector_performance[sector] = {
                    'avg_change': np.mean(sector_changes),
                    'stocks_count': len(sector_changes),
                    'positive_stocks': len([c for c in sector_changes if c > 0]),
                    'negative_stocks': len([c for c in sector_changes if c < 0])
                }
        
        return sector_performance
    
    def search_by_criteria(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search stocks by specific criteria (market cap, PE ratio, etc.)"""
        # This would implement advanced filtering
        # For now, return popular stocks that match basic criteria
        
        popular_stocks = [
            'TCS.NS', 'INFY.NS', 'RELIANCE.NS', 'HDFCBANK.NS', 'ICICIBANK.NS',
            'WIPRO.NS', 'SBIN.NS', 'ITC.NS', 'HINDUNILVR.NS', 'MARUTI.NS'
        ]
        
        results = []
        for symbol in popular_stocks:
            try:
                quote = self.get_live_stock_quote(symbol)
                if 'error' not in quote:
                    # Apply basic filtering based on criteria
                    if self._matches_criteria(quote, criteria):
                        results.append(quote)
            except:
                continue
        
        return results
    
    def _matches_criteria(self, quote: Dict[str, Any], criteria: Dict[str, Any]) -> bool:
        """Check if stock matches the given criteria"""
        # Example criteria matching
        if 'min_price' in criteria and quote.get('current_price', 0) < criteria['min_price']:
            return False
        
        if 'max_price' in criteria and quote.get('current_price', 0) > criteria['max_price']:
            return False
        
        if 'sector' in criteria and quote.get('sector', '').lower() != criteria['sector'].lower():
            return False
        
        return True

# Test the real-time functionality
if __name__ == "__main__":
    fetcher = RealTimeStockFetcher()
    
    print("=== Testing Real-time Stock Search ===")
    
    # Test search functionality
    test_queries = ['TCS', 'Reliance', 'HDFC', 'Wipro']
    
    for query in test_queries:
        print(f"\nSearching for '{query}':")
        results = fetcher.search_stocks_realtime(query, limit=3)
        for result in results:
            print(f"  {result['symbol']} - {result['name']} ({result['source']})")
    
    # Test live quote
    print(f"\n=== Testing Live Quote ===")
    quote = fetcher.get_live_stock_quote('TCS.NS')
    if 'error' not in quote:
        print(f"TCS: ₹{quote['current_price']} ({quote.get('change_percent', 0):.2f}%)")
    
    # Test market movers
    print(f"\n=== Testing Market Movers ===")
    gainers = fetcher.get_market_movers('gainers', 3)
    print("Top Gainers:")
    for stock in gainers:
        print(f"  {stock['symbol']}: +{stock.get('change_percent', 0):.2f}%")
