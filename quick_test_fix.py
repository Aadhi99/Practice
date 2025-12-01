#!/usr/bin/env python3
"""
Quick test to verify Two Traders Methodology fixes
"""

import pandas as pd
import numpy as np
from two_traders_methodology import TwoTradersMethodology

def test_missing_methods():
    """Test that previously missing methods now work"""
    
    # Create sample data
    data = pd.DataFrame({
        'Date': pd.date_range('2023-01-01', periods=50),
        'Open': np.random.randint(90, 110, 50),
        'High': np.random.randint(100, 120, 50),
        'Low': np.random.randint(80, 100, 50),
        'Close': np.random.randint(90, 110, 50),
        'Volume': np.random.randint(1000, 10000, 50)
    })
    
    print("🧪 Testing Two Traders Methodology Fixes...")
    
    try:
        # Initialize methodology
        methodology = TwoTradersMethodology(data)
        print("✅ Class initialization: SUCCESS")
        
        # Test previously missing methods
        support_levels = methodology._identify_support_levels()
        print(f"✅ _identify_support_levels: SUCCESS - Found {len(support_levels)} levels")
        
        resistance_levels = methodology._identify_resistance_levels()
        print(f"✅ _identify_resistance_levels: SUCCESS - Found {len(resistance_levels)} levels")
        
        breakout_prob = methodology._calculate_breakout_probability()
        print(f"✅ _calculate_breakout_probability: SUCCESS - Probability: {breakout_prob:.1f}%")
        
        momentum_score = methodology._calculate_momentum_score()
        print(f"✅ _calculate_momentum_score: SUCCESS - Score: {momentum_score:.2f}")
        
        # Test main analysis methods
        mistake_analysis = methodology.mistake_trader_analysis()
        print("✅ mistake_trader_analysis: SUCCESS")
        
        method_analysis = methodology.method_trader_analysis()
        print("✅ method_trader_analysis: SUCCESS")
        
        # Test Enhanced Two Traders analysis
        predictions = methodology.predict_tomorrow_prices()
        print(f"✅ predict_tomorrow_prices: SUCCESS - Confidence: {predictions.confidence:.1f}%")
        
        print("\n🎉 ALL TESTS PASSED! Enhanced Two Traders analysis should work now.")
        return True
        
    except AttributeError as e:
        print(f"❌ AttributeError: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_missing_methods()
