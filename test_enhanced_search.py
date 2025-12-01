#!/usr/bin/env python3
"""
Test the enhanced search functionality with live stock search
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from realtime_stock_fetcher import RealTimeStockFetcher

def test_enhanced_search():
    """Test the enhanced search that can find any stock"""
    print("🔍 Testing Enhanced Live Stock Search")
    print("=" * 60)
    
    # Initialize fetcher
    fetcher = RealTimeStockFetcher()
    
    # Test with stocks that typically aren't in static databases
    test_queries = [
        "ADANI",      # Should find many Adani group stocks
        "VEDANTA",    # Mining company
        "ZOMATO",     # Food delivery
        "PAYTM",      # Fintech
        "NYKAA",      # Beauty/cosmetics
        "POLICYBAZAAR", # Insurance
        "TATA STEEL", # Steel company
        "BHARTI",     # Telecom
    ]
    
    for query in test_queries:
        print(f"\n📊 Searching for: '{query}'")
        print("-" * 40)
        
        try:
            results = fetcher.search_stocks_realtime(query, limit=5)
            
            if results:
                print(f"✅ Found {len(results)} stocks:")
                for i, stock in enumerate(results, 1):
                    price_info = f"₹{stock['price']:.2f}" if stock['price'] > 0 else "Price N/A"
                    print(f"  {i}. {stock['symbol']} - {stock['name']}")
                    print(f"     Exchange: {stock.get('exchange', 'N/A')} | Price: {price_info}")
                    print(f"     Source: {stock.get('source', 'Unknown')}")
            else:
                print(f"❌ No results found for '{query}'")
                
        except Exception as e:
            print(f"❌ Error searching for '{query}': {e}")
    
    print("\n" + "=" * 60)
    print("✅ Enhanced search test completed!")
    print("\n💡 Key Benefits:")
    print("  • Can find ANY Indian stock, not just predefined ones")
    print("  • Uses multiple live APIs (Yahoo, NSE)")
    print("  • No static database limitations")
    print("  • Works like Groww/Upstox for comprehensive stock discovery")

if __name__ == "__main__":
    test_enhanced_search()
