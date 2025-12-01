#!/usr/bin/env python3
"""
Live Stock Search Engine - Find ANY stock from NSE/BSE
No static database needed - fetches all stocks dynamically
"""

import requests
import json
import re
from typing import List, Dict, Any
from datetime import datetime
import urllib3
import ssl

# Disable SSL warnings for corporate networks
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context

class LiveStockSearchEngine:
    """
    Live stock search engine that can find ANY Indian stock
    without relying on static databases
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.verify = False
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        print("🚀 Live Stock Search Engine initialized")
    
    def search_yahoo_finance_live(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Search Yahoo Finance for live stock symbols
        This can find ANY stock, not just predefined ones
        """
        results = []
        
        try:
            # Yahoo Finance Search API
            url = "https://query1.finance.yahoo.com/v1/finance/search"
            params = {
                'q': query,
                'lang': 'en-US',
                'region': 'US',
                'quotesCount': limit,
                'newsCount': 0,
                'enableFuzzyQuery': False
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'quotes' in data:
                    for quote in data['quotes']:
                        symbol = quote.get('symbol', '')
                        
                        # Prioritize Indian stocks (.NS, .BO)
                        if '.NS' in symbol or '.BO' in symbol or 'NSE' in quote.get('exchange', ''):
                            results.append({
                                'symbol': symbol,
                                'name': quote.get('longname', quote.get('shortname', symbol)),
                                'exchange': quote.get('exchange', 'NSE'),
                                'type': quote.get('quoteType', 'EQUITY'),
                                'price': 0,  # Will be fetched separately
                                'source': 'Yahoo Live Search'
                            })
                
                print(f"✅ Yahoo Live Search found {len(results)} Indian stocks for '{query}'")
                
        except Exception as e:
            print(f"❌ Yahoo Live Search error: {e}")
        
        return results[:limit]
    
    def search_nse_live(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search NSE directly for live stock symbols
        """
        results = []
        
        try:
            # NSE Search API (alternative approach)
            url = "https://www.nseindia.com/api/search/autocomplete"
            params = {'q': query}
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
                'Accept-Language': 'en-US,en;q=0.9',
                'Referer': 'https://www.nseindia.com/'
            }
            
            response = self.session.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'symbols' in data:
                    for item in data['symbols']:
                        symbol = item.get('symbol', '')
                        if symbol:
                            results.append({
                                'symbol': f"{symbol}.NS",
                                'name': item.get('symbol_info', symbol),
                                'exchange': 'NSE',
                                'type': 'EQUITY',
                                'price': 0,
                                'source': 'NSE Live Search'
                            })
                
                print(f"✅ NSE Live Search found {len(results)} stocks for '{query}'")
                
        except Exception as e:
            print(f"❌ NSE Live Search error: {e}")
        
        return results[:limit]
    
    def search_fuzzy_yahoo(self, query: str, limit: int = 15) -> List[Dict[str, Any]]:
        """
        Fuzzy search using Yahoo Finance with broader parameters
        """
        results = []
        
        try:
            # Try different variations of the query
            search_variations = [
                query,
                f"{query}.NS",
                f"{query}.BO", 
                f"{query} LIMITED",
                f"{query} LTD",
                query.upper(),
                query.lower()
            ]
            
            for search_term in search_variations:
                try:
                    url = "https://query1.finance.yahoo.com/v1/finance/search"
                    params = {
                        'q': search_term,
                        'lang': 'en-US',
                        'region': 'IN',  # India region
                        'quotesCount': 5,
                        'newsCount': 0,
                        'enableFuzzyQuery': True
                    }
                    
                    response = self.session.get(url, params=params, timeout=8)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        if 'quotes' in data:
                            for quote in data['quotes']:
                                symbol = quote.get('symbol', '')
                                
                                # Focus on Indian exchanges
                                if any(suffix in symbol for suffix in ['.NS', '.BO']) or \
                                   any(exchange in quote.get('exchange', '') for exchange in ['NSI', 'BOM', 'NSE']):
                                    
                                    result = {
                                        'symbol': symbol,
                                        'name': quote.get('longname', quote.get('shortname', symbol)),
                                        'exchange': quote.get('exchange', 'NSE'),
                                        'type': quote.get('quoteType', 'EQUITY'),
                                        'price': 0,
                                        'source': 'Yahoo Fuzzy Search'
                                    }
                                    
                                    # Avoid duplicates
                                    if not any(r['symbol'] == symbol for r in results):
                                        results.append(result)
                                        
                except Exception as e:
                    continue  # Try next variation
                    
                if len(results) >= limit:
                    break
                    
            print(f"✅ Yahoo Fuzzy Search found {len(results)} stocks for '{query}'")
            
        except Exception as e:
            print(f"❌ Yahoo Fuzzy Search error: {e}")
        
        return results[:limit]
    
    def comprehensive_stock_search(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Comprehensive search using all available methods
        This can find virtually ANY Indian stock
        """
        print(f"🔍 Comprehensive live search for: '{query}'")
        
        all_results = []
        
        # Method 1: Yahoo Finance Live Search
        yahoo_results = self.search_yahoo_finance_live(query, limit//3)
        all_results.extend(yahoo_results)
        
        # Method 2: NSE Live Search
        nse_results = self.search_nse_live(query, limit//3)
        all_results.extend(nse_results)
        
        # Method 3: Fuzzy Yahoo Search  
        fuzzy_results = self.search_fuzzy_yahoo(query, limit//3)
        all_results.extend(fuzzy_results)
        
        # Remove duplicates based on symbol
        seen_symbols = set()
        unique_results = []
        
        for result in all_results:
            symbol = result['symbol']
            if symbol not in seen_symbols:
                seen_symbols.add(symbol)
                unique_results.append(result)
        
        print(f"✅ Total unique stocks found: {len(unique_results)}")
        
        return unique_results[:limit]

def test_live_search():
    """Test the live search engine"""
    print("🧪 Testing Live Stock Search Engine")
    print("=" * 50)
    
    engine = LiveStockSearchEngine()
    
    # Test with different types of queries
    test_queries = [
        "TATA",       # Should find TATA companies
        "ADANI",      # Should find Adani group stocks  
        "BAJAJ",      # Should find Bajaj group stocks
        "HDFC",       # Should find HDFC stocks
        "RELIANCE",   # Should find Reliance
        "INFOSYS",    # Should find Infosys
    ]
    
    for query in test_queries:
        print(f"\n📊 Searching for: '{query}'")
        results = engine.comprehensive_stock_search(query, limit=10)
        
        if results:
            for i, stock in enumerate(results[:5], 1):
                print(f"  {i}. {stock['symbol']} - {stock['name']}")
                print(f"     Exchange: {stock['exchange']} | Source: {stock['source']}")
        else:
            print(f"  No results found for '{query}'")
    
    print("\n" + "=" * 50)
    print("✅ Live search test completed!")

if __name__ == "__main__":
    test_live_search()
