#!/usr/bin/env python3
"""
Test the missing methods in TwoTradersMethodology
"""

import sys
import pandas as pd
import numpy as np

try:
    from two_traders_methodology import TwoTradersMethodology
    
    # Create simple test data
    dates = pd.date_range(start='2024-01-01', periods=50, freq='D')
    data = pd.DataFrame({
        'Date': dates,
        'Open': np.random.uniform(100, 110, 50),
        'High': np.random.uniform(105, 115, 50),
        'Low': np.random.uniform(95, 105, 50),
        'Close': np.random.uniform(100, 110, 50),
        'Volume': np.random.randint(10000, 50000, 50)
    })
    
    print("Creating TwoTradersMethodology instance...")
    methodology = TwoTradersMethodology(data)
    
    print("Testing missing methods...")
    
    # Test the methods that were missing
    print("1. Testing _identify_support_levels...")
    support_levels = methodology._identify_support_levels()
    print(f"   ✅ Support levels: {support_levels}")
    
    print("2. Testing _identify_resistance_levels...")
    resistance_levels = methodology._identify_resistance_levels()
    print(f"   ✅ Resistance levels: {resistance_levels}")
    
    print("3. Testing _calculate_breakout_probability...")
    breakout_prob = methodology._calculate_breakout_probability()
    print(f"   ✅ Breakout probability: {breakout_prob:.1f}%")
    
    print("4. Testing predict_tomorrow_prices...")
    predictions = methodology.predict_tomorrow_prices()
    print(f"   ✅ Tomorrow predictions: High={predictions.tomorrow_high:.2f}, Low={predictions.tomorrow_low:.2f}")
    
    print("5. Testing get_complete_analysis...")
    complete_analysis = methodology.get_complete_analysis()
    print(f"   ✅ Complete analysis keys: {list(complete_analysis.keys())}")
    
    print("\n🎉 All tests passed! The missing methods have been successfully added.")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
except AttributeError as e:
    print(f"❌ Missing method error: {e}")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
