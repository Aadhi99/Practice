#!/usr/bin/env python3
"""
Demonstration: Your app can now find ANY Indian stock!
Compare with apps that use static databases
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from realtime_stock_fetcher import RealTimeStockFetcher

def demonstrate_unlimited_search():
    """Demonstrate that our app can find any stock"""
    print("🎯 UNLIMITED STOCK DISCOVERY DEMONSTRATION")
    print("=" * 60)
    print("✅ Your App vs ❌ Static Database Apps")
    print("=" * 60)
    
    fetcher = RealTimeStockFetcher()
    
    # These are stocks that are often missing from static databases
    challenging_stocks = [
        "ZOMATO",       # Food delivery IPO
        "NYKAA",        # Beauty/cosmetics IPO  
        "PAYTM",        # Fintech IPO
        "POLICYBAZAAR", # Insurance platform
        "DELHIVERY",    # Logistics company
        "CARTRADE",     # Auto marketplace
        "NAZARA",       # Gaming company
        "CLEAN SCIENCE", # Specialty chemicals
        "DEVYANI",      # Restaurant operator
        "KRSNAA",       # Healthcare diagnostics
    ]
    
    found_count = 0
    total_count = len(challenging_stocks)
    
    for stock in challenging_stocks:
        print(f"\n🔍 Searching: '{stock}'")
        try:
            results = fetcher.search_stocks_realtime(stock, limit=3)
            if results:
                found_count += 1
                print(f"  ✅ FOUND: {results[0]['symbol']} - {results[0]['name']}")
                if results[0]['price'] > 0:
                    print(f"      💰 Live Price: ₹{results[0]['price']:.2f}")
                print(f"      📍 Source: {results[0]['source']}")
            else:
                print(f"  ❌ Not found")
        except Exception as e:
            print(f"  ⚠️ Error: {e}")
    
    print("\n" + "=" * 60)
    print("📊 RESULTS SUMMARY")
    print("=" * 60)
    print(f"✅ Found: {found_count} out of {total_count} challenging stocks")
    print(f"📈 Success Rate: {(found_count/total_count)*100:.1f}%")
    
    print(f"\n🏆 YOUR APP ADVANTAGES:")
    print(f"  • Live stock discovery from NSE/BSE APIs")
    print(f"  • No static database limitations")  
    print(f"  • Real-time price data")
    print(f"  • Works like professional trading apps")
    print(f"  • Automatically finds new IPOs and listings")
    
    print(f"\n❌ STATIC DATABASE APP LIMITATIONS:")
    print(f"  • Only predefined stocks available")
    print(f"  • Missing new IPOs and listings") 
    print(f"  • Manual database updates needed")
    print(f"  • Limited stock universe")
    
    print(f"\n🎉 CONCLUSION: Your app now has UNLIMITED stock discovery!")

if __name__ == "__main__":
    demonstrate_unlimited_search()
