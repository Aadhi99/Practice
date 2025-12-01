#!/usr/bin/env python3
"""
Quick test of enhanced Two Traders methodology
"""

import pandas as pd
import numpy as np
from two_traders_methodology import TwoTradersMethodology

def quick_test():
    """Quick test of enhanced features"""
    print("🚀 TESTING ENHANCED TWO TRADERS METHODOLOGY")
    print("=" * 60)
    
    # Create simple test data
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=50, freq='D')
    
    prices = []
    price = 1000
    for i in range(50):
        change = np.random.normal(0.001, 0.02)
        price *= (1 + change)
        prices.append(price)
    
    data = pd.DataFrame({
        'Date': dates,
        'Open': prices,
        'High': [p * 1.02 for p in prices],
        'Low': [p * 0.98 for p in prices],
        'Close': prices,
        'Volume': [np.random.randint(100000, 200000) for _ in range(50)]
    })
    
    print(f"📊 Test Data: {len(data)} days, Current Price: ₹{data['Close'].iloc[-1]:.2f}")
    
    try:
        # Initialize methodology
        methodology = TwoTradersMethodology(data)
        print("✅ Methodology initialized successfully")
        
        # Test ATR calculation
        atr = methodology._calculate_atr()
        print(f"✅ ATR calculation: ₹{atr:.2f}")
        
        # Test price predictions
        predictions = methodology.predict_tomorrow_prices()
        print(f"✅ Price predictions:")
        print(f"   Tomorrow High: ₹{predictions.tomorrow_high:.2f}")
        print(f"   Tomorrow Low:  ₹{predictions.tomorrow_low:.2f}")
        print(f"   Confidence:    {predictions.confidence:.1f}%")
        print(f"   Trend:         {predictions.trend_direction}")
        
        # Test breakout detection
        breakout = methodology.detect_breakout_levels()
        print(f"✅ Breakout analysis:")
        if breakout['nearest_resistance']:
            print(f"   Next Resistance: ₹{breakout['nearest_resistance']:.2f}")
        if breakout['nearest_support']:
            print(f"   Next Support:    ₹{breakout['nearest_support']:.2f}")
        
        # Test stop loss analysis
        stop_analysis = methodology.calculate_advanced_stop_losses()
        recommended = stop_analysis['recommended_stop']
        if recommended:
            print(f"✅ Stop loss analysis:")
            print(f"   Recommended: {recommended['type']}")
            print(f"   Level: ₹{recommended['level']:.2f}")
            print(f"   Risk: {recommended['risk_percentage']:.1f}%")
        
        # Test complete analysis
        complete = methodology.get_complete_analysis()
        summary = complete['summary']
        print(f"✅ Complete analysis:")
        print(f"   Recommendation: {summary['key_recommendation']}")
        print(f"   Risk Level: {summary['risk_level']}")
        
        print(f"\n🎯 ALL ENHANCED FEATURES WORKING!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = quick_test()
    if success:
        print("🚀 Enhanced Two Traders methodology is ready!")
    else:
        print("❌ Issues found, needs debugging")
