#!/usr/bin/env python3
"""
Verification that Enhanced Two Traders Methodology is working
"""

def verify_enhanced_features():
    """Verify all enhanced features are working"""
    print("🔍 VERIFYING ENHANCED TWO TRADERS METHODOLOGY")
    print("=" * 60)
    
    try:
        # Test 1: Import
        print("1. Testing imports...")
        from two_traders_methodology import TwoTradersMethodology, PredictionModel, TradingSetup
        print("   ✅ All imports successful")
        
        # Test 2: Basic data setup
        print("2. Testing data setup...")
        import pandas as pd
        import numpy as np
        
        data = pd.DataFrame({
            'Open': [100] * 30,
            'High': [105] * 30,
            'Low': [95] * 30,
            'Close': [102] * 30,
            'Volume': [100000] * 30
        })
        print("   ✅ Test data created")
        
        # Test 3: Methodology initialization
        print("3. Testing methodology initialization...")
        methodology = TwoTradersMethodology(data)
        print("   ✅ Methodology initialized")
        
        # Test 4: Core calculations
        print("4. Testing core calculations...")
        atr = methodology._calculate_atr()
        trend = methodology._calculate_trend_strength()
        volume_ratio = methodology._calculate_volume_ratio()
        rsi = methodology._calculate_rsi()
        print(f"   ✅ ATR: {atr:.2f}")
        print(f"   ✅ Trend Strength: {trend:.2f}")
        print(f"   ✅ Volume Ratio: {volume_ratio:.2f}")
        print(f"   ✅ RSI: {rsi:.1f}")
        
        # Test 5: Price predictions
        print("5. Testing price predictions...")
        predictions = methodology.predict_tomorrow_prices()
        print(f"   ✅ Tomorrow High: ₹{predictions.tomorrow_high:.2f}")
        print(f"   ✅ Confidence: {predictions.confidence:.1f}%")
        
        # Test 6: Breakout detection
        print("6. Testing breakout detection...")
        breakout = methodology.detect_breakout_levels()
        print(f"   ✅ Breakout analysis completed")
        
        # Test 7: Stop loss analysis
        print("7. Testing stop loss analysis...")
        stop_analysis = methodology.calculate_advanced_stop_losses()
        print(f"   ✅ Stop loss analysis completed")
        
        # Test 8: Complete analysis
        print("8. Testing complete analysis...")
        complete = methodology.get_complete_analysis()
        print(f"   ✅ Complete analysis ready")
        
        print(f"\n🎯 ALL TESTS PASSED - ENHANCED FEATURES WORKING!")
        print("=" * 60)
        
        # Show sample output
        print("📊 SAMPLE OUTPUT:")
        summary = complete['summary']
        print(f"Current Price: {summary['current_price']}")
        print(f"Tomorrow High Prediction: {summary['tomorrow_prediction']['high']}")
        print(f"Recommendation: {summary['key_recommendation']}")
        print(f"Risk Level: {summary['risk_level']}")
        
        print("\n✅ Enhanced Two Traders Methodology is fully functional!")
        return True
        
    except Exception as e:
        print(f"❌ Error during verification: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = verify_enhanced_features()
    if success:
        print("\n🚀 READY TO USE: Enhanced app with predictions, breakout levels, and advanced stop losses!")
    else:
        print("\n❌ Verification failed")
