#!/usr/bin/env python3
"""
Test script to verify enhanced live quotes display all metrics correctly
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from realtime_stock_fetcher import RealTimeStockFetcher

def test_enhanced_quotes():
    """Test that our enhanced quotes include day high/low and market cap"""
    print("🔍 Testing Enhanced Live Quotes")
    print("=" * 50)
    
    # Initialize fetcher
    fetcher = RealTimeStockFetcher()
    
    # Test symbols
    test_symbols = ['TCS', 'INFY', 'RELIANCE']
    
    for symbol in test_symbols:
        print(f"\n📊 Testing {symbol}:")
        quote = fetcher.get_live_stock_quote(symbol)
        
        if quote and 'current_price' in quote:
            print(f"  Current Price: ₹{quote.get('current_price', 0):.2f}")
            print(f"  Day High: ₹{quote.get('day_high', 0):.2f}")
            print(f"  Day Low: ₹{quote.get('day_low', 0):.2f}")
            print(f"  Volume: {quote.get('volume', 0):,}")
            
            # Format market cap properly
            market_cap = quote.get('market_cap', 'N/A')
            if market_cap and market_cap != 'N/A' and isinstance(market_cap, (int, float)):
                if market_cap > 1_00_000_00_00_000:  # > 1 Lakh Crore
                    mc_formatted = f"₹{market_cap / 1_00_000_00_00_000:.2f} Lakh Cr"
                elif market_cap > 10_000_00_00_000:  # > 10,000 Crore
                    mc_formatted = f"₹{market_cap / 1_00_00_00_000:.2f} Cr"
                else:
                    mc_formatted = f"₹{market_cap:,.0f}"
            else:
                mc_formatted = 'N/A'
            
            print(f"  Market Cap: {mc_formatted}")
            print(f"  Source: {quote.get('source', 'Unknown')}")
            
            # Check if day high/low are properly populated
            if quote.get('day_high', 0) > 0 and quote.get('day_low', 0) > 0:
                print("  ✅ Day High/Low data available")
            else:
                print("  ❌ Day High/Low data missing")
                
            # Check if market cap is properly populated  
            if market_cap and market_cap != 'N/A':
                print("  ✅ Market Cap data available")
            else:
                print("  ❌ Market Cap data missing")
        else:
            print(f"  ❌ Failed to get quote for {symbol}")
    
    print("\n" + "=" * 50)
    print("✅ Enhanced quotes test completed!")

if __name__ == "__main__":
    test_enhanced_quotes()
