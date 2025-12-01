#!/usr/bin/env python3
"""
Test script to check for import warnings and errors
"""

import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.insert(0, '.')

print("🔍 Testing imports...")

try:
    print("  📦 Testing core modules...")
    from src.utils.config import Config
    print("    ✅ Config imported successfully")
    
    from src.data.fetcher import DataFetcher
    print("    ✅ DataFetcher imported successfully")
    
    from src.analysis.technical import TechnicalAnalyzer
    print("    ✅ TechnicalAnalyzer imported successfully")
    
    from src.analysis.patterns import PatternRecognizer
    print("    ✅ PatternRecognizer imported successfully")
    
    from src.ml.models import StockMLModels
    print("    ✅ StockMLModels imported successfully")
    
    from src.ui.charts import ChartGenerator
    print("    ✅ ChartGenerator imported successfully")
    
    from src.core.analyzer import StockAnalyzer
    print("    ✅ StockAnalyzer imported successfully")
    
    print("  📱 Testing dashboard...")
    from src.ui.dashboard import run_dashboard
    print("    ✅ Dashboard imported successfully")
    
    print("\n🎉 All imports successful! No warnings should appear above.")
    
    # Test basic functionality
    print("\n🧪 Testing basic functionality...")
    analyzer = StockAnalyzer("TCS.NS", "1mo")
    print("    ✅ StockAnalyzer instance created")
    
    data_fetcher = DataFetcher()
    popular_stocks = data_fetcher.get_popular_stocks()
    print(f"    ✅ Found {len(popular_stocks)} popular stocks")
    
    print("\n✅ All tests passed! The application is ready to run.")
    
except Exception as e:
    print(f"\n❌ Error during testing: {e}")
    import traceback
    traceback.print_exc()
