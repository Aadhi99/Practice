#!/usr/bin/env python3
"""
Comprehensive verification of TwoTradersMethodology fixes
"""

def test_two_traders_complete():
    """Test complete Two Traders functionality"""
    
    try:
        import pandas as pd
        import numpy as np
        from two_traders_methodology import TwoTradersMethodology
        
        print("=== Testing TwoTradersMethodology Complete Functionality ===")
        
        # Create realistic test data
        np.random.seed(42)
        dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
        
        prices = []
        price = 100
        for i in range(100):
            change = np.random.normal(0.001, 0.02)  # 0.1% mean, 2% std
            price *= (1 + change)
            prices.append(price)
        
        data = pd.DataFrame({
            'Date': dates,
            'Open': prices,
            'High': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'Low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'Close': prices,
            'Volume': [np.random.randint(10000, 100000) for _ in range(100)]
        })
        
        print(f"✅ Created test data with {len(data)} rows")
        
        # Test basic instantiation
        methodology = TwoTradersMethodology(data)
        print("✅ TwoTradersMethodology instance created successfully")
        
        # Test individual methods
        print("\n=== Testing Individual Methods ===")
        
        # Test helper methods
        print("1. Testing helper calculation methods...")
        
        atr = methodology._calculate_atr()
        print(f"   ✅ ATR: {atr:.2f}")
        
        rsi = methodology._calculate_rsi()
        print(f"   ✅ RSI: {rsi:.2f}")
        
        trend_strength = methodology._calculate_trend_strength()
        print(f"   ✅ Trend Strength: {trend_strength:.2f}")
        
        volume_ratio = methodology._calculate_volume_ratio()
        print(f"   ✅ Volume Ratio: {volume_ratio:.2f}")
        
        momentum = methodology._calculate_momentum_score()
        print(f"   ✅ Momentum Score: {momentum:.2f}")
        
        # Test prediction methods
        print("\n2. Testing prediction methods...")
        
        support_levels = methodology._identify_support_levels()
        print(f"   ✅ Support Levels: {len(support_levels)} levels identified")
        
        resistance_levels = methodology._identify_resistance_levels()
        print(f"   ✅ Resistance Levels: {len(resistance_levels)} levels identified")
        
        breakout_prob = methodology._calculate_breakout_probability()
        print(f"   ✅ Breakout Probability: {breakout_prob:.1f}%")
        
        trend_direction = methodology._predict_trend_direction()
        print(f"   ✅ Trend Direction: {trend_direction}")
        
        # Test main analysis methods
        print("\n=== Testing Main Analysis Methods ===")
        
        # Test mistake trader analysis
        print("3. Testing mistake trader analysis...")
        mistake_analysis = methodology.mistake_trader_analysis()
        print(f"   ✅ Mistake Trader Analysis completed")
        print(f"   - Approach: {mistake_analysis['approach']}")
        print(f"   - Success Rate: {mistake_analysis['success_rate']}")
        
        # Test method trader analysis  
        print("4. Testing method trader analysis...")
        method_analysis = methodology.method_trader_analysis()
        print(f"   ✅ Method Trader Analysis completed")
        print(f"   - Approach: {method_analysis['approach']}")
        print(f"   - Success Rate: {method_analysis['success_rate']}")
        print(f"   - Valid Setups: {len(method_analysis['valid_setups'])}")
        
        # Test enhanced prediction methods
        print("\n5. Testing enhanced prediction methods...")
        
        price_predictions = methodology.predict_tomorrow_prices()
        print(f"   ✅ Price Predictions completed")
        print(f"   - Tomorrow High: ₹{price_predictions.tomorrow_high:.2f}")
        print(f"   - Tomorrow Low: ₹{price_predictions.tomorrow_low:.2f}")
        print(f"   - Confidence: {price_predictions.confidence:.1f}%")
        
        breakout_analysis = methodology.detect_breakout_levels()
        print(f"   ✅ Breakout Analysis completed")
        print(f"   - Nearest Resistance: ₹{breakout_analysis.get('nearest_resistance', 0):.2f}")
        print(f"   - Nearest Support: ₹{breakout_analysis.get('nearest_support', 0):.2f}")
        
        entry_exit = methodology.calculate_precise_entry_exit()
        print(f"   ✅ Entry/Exit Analysis completed")
        print(f"   - Entry Options: {len(entry_exit['all_entry_options'])}")
        
        stop_loss_analysis = methodology.calculate_advanced_stop_losses()
        print(f"   ✅ Stop Loss Analysis completed")
        print(f"   - Stop Options: {len(stop_loss_analysis['all_stop_options'])}")
        
        # Test complete analysis
        print("\n=== Testing Complete Analysis ===")
        
        complete_analysis = methodology.get_complete_analysis()
        print(f"   ✅ Complete Analysis completed")
        print(f"   - Analysis Sections: {list(complete_analysis.keys())}")
        
        summary = complete_analysis['summary']
        print(f"   - Current Price: {summary['current_price']}")
        print(f"   - Tomorrow Prediction: {summary['tomorrow_prediction']['high']}")
        print(f"   - Risk Level: {summary['risk_level']}")
        print(f"   - Key Recommendation: {summary['key_recommendation']}")
        
        print("\n🎉 ALL TESTS PASSED! TwoTradersMethodology is working correctly!")
        print("\n✅ The Enhanced Two Traders analysis should now work in the Streamlit app.")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        return False
    except AttributeError as e:
        print(f"❌ Missing Method Error: {e}")
        print("   This indicates some methods are still missing.")
        return False
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_two_traders_complete()
    if success:
        print("\n🚀 Ready to test in Streamlit app!")
    else:
        print("\n❌ Issues found - need to fix before using in app.")
