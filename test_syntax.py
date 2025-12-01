#!/usr/bin/env python3
"""
Simple syntax test for two_traders_methodology
"""

import sys
import traceback

try:
    print("Testing import...")
    from two_traders_methodology import TwoTradersMethodology
    print("✅ Import successful!")
    
    # Test basic functionality
    import pandas as pd
    import numpy as np
    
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
    print("✅ Instance created successfully!")
    
    print("Testing basic methods...")
    mistake_analysis = methodology.mistake_trader_analysis()
    print("✅ Mistake trader analysis works!")
    
    method_analysis = methodology.method_trader_analysis()
    print("✅ Method trader analysis works!")
    
    print("All tests passed! ✅")
    
except Exception as e:
    print(f"❌ Error occurred: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
