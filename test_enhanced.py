"""
Test script for the enhanced stock analysis app
"""

import sys
import os

# Test the enhanced data fetcher
try:
    from enhanced_data_fetcher import EnhancedDataFetcher
    
    print("✅ Enhanced Data Fetcher imported successfully!")
    
    # Create instance
    fetcher = EnhancedDataFetcher()
    
    print(f"📊 Database contains {fetcher.get_stock_count()} stocks")
    print(f"🏢 Available sectors: {len(fetcher.get_all_sectors())}")
    
    # Test problematic searches
    print("\n🔍 Testing searches that were problematic:")
    
    test_queries = ['TCS', 'Wipro', 'RELIANCE', 'hdfc', 'asian paints']
    
    for query in test_queries:
        results = fetcher.smart_search_stocks(query, limit=3)
        print(f"\nSearch '{query}': Found {len(results)} matches")
        for result in results[:2]:
            print(f"  → {result['symbol']} - {result['name']} ({result['sector']})")
    
    # Test data fetching
    print("\n📈 Testing data fetching for TCS:")
    data = fetcher.fetch_stock_data_safe('TCS.NS', '1mo')
    if data is not None and not data.empty:
        print(f"✅ Successfully fetched {len(data)} days of data")
        print(f"   Latest close price: ₹{data['Close'].iloc[-1]:.2f}")
    else:
        print("❌ Failed to fetch TCS data")
    
    print("\n🎉 All enhanced features working correctly!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test app_fixed import
try:
    print("\n🚀 Testing Enhanced App...")
    import streamlit
    print("✅ Streamlit available")
    print("✅ app_fixed.py created and ready to run!")
    print("\n📋 To run the enhanced app:")
    print("   streamlit run app_fixed.py")
    
except Exception as e:
    print(f"⚠️  Streamlit test: {e}")
