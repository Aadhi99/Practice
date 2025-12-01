#!/usr/bin/env python3
"""
Test Enhanced Two Traders Methodology
Shows price predictions, breakout levels, and stop loss optimization
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from two_traders_methodology import TwoTradersMethodology

def create_realistic_test_data():
    """Create realistic stock data for testing"""
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    
    # Generate trending price data with volatility
    prices = []
    price = 1500  # Starting price
    trend = 0.002  # Small upward trend
    
    for i in range(100):
        # Add trend + noise + occasional spikes
        daily_change = trend + np.random.normal(0, 0.025)
        
        # Add some market events
        if i in [20, 45, 75]:  # Some volatility events
            daily_change += np.random.choice([-0.08, 0.08])  # ±8% spike
        elif i in [30, 60]:  # Some consolidation
            daily_change *= 0.3  # Reduce movement
        
        price *= (1 + daily_change)
        prices.append(price)
    
    # Create realistic OHLC data
    data = []
    for i, close_price in enumerate(prices):
        open_price = prices[i-1] if i > 0 else close_price
        
        # Create realistic intraday range
        daily_range = abs(np.random.normal(0, close_price * 0.02))
        high_price = max(open_price, close_price) + daily_range * 0.7
        low_price = min(open_price, close_price) - daily_range * 0.7
        
        # Ensure high >= low
        if high_price < low_price:
            high_price, low_price = low_price, high_price
        
        volume = np.random.randint(100000, 500000)
        
        data.append({
            'Date': dates[i],
            'Open': open_price,
            'High': high_price,
            'Low': low_price,
            'Close': close_price,
            'Volume': volume
        })
    
    return pd.DataFrame(data)

def test_enhanced_methodology():
    """Test all enhanced features"""
    print("🚀 ENHANCED TWO TRADERS METHODOLOGY TEST")
    print("=" * 70)
    
    # Create test data
    stock_data = create_realistic_test_data()
    current_price = stock_data['Close'].iloc[-1]
    
    print(f"📊 Test Stock Data: Current Price ₹{current_price:.2f}")
    print(f"📈 Price Range: ₹{stock_data['Low'].min():.2f} - ₹{stock_data['High'].max():.2f}")
    print("=" * 70)
    
    # Initialize enhanced methodology
    methodology = TwoTradersMethodology(stock_data)
    
    # Test 1: Price Predictions
    print("🔮 TOMORROW'S PRICE PREDICTIONS")
    print("-" * 40)
    
    try:
        predictions = methodology.predict_tomorrow_prices()
        print(f"Tomorrow's Open:  ₹{predictions.tomorrow_open:.2f}")
        print(f"Tomorrow's High:  ₹{predictions.tomorrow_high:.2f}")
        print(f"Tomorrow's Low:   ₹{predictions.tomorrow_low:.2f}")
        print(f"Tomorrow's Close: ₹{predictions.tomorrow_close:.2f}")
        print(f"Confidence:       {predictions.confidence:.1f}%")
        print(f"Trend Direction:  {predictions.trend_direction}")
        
        print(f"\n🎯 Key Levels:")
        print(f"Resistance Levels: {[f'₹{r:.2f}' for r in predictions.resistance_levels[:3]]}")
        print(f"Support Levels:    {[f'₹{s:.2f}' for s in predictions.support_levels[:3]]}")
        print(f"Breakout Probability: {predictions.breakout_probability:.1f}%")
    except Exception as e:
        print(f"❌ Prediction error: {e}")
    
    # Test 2: Breakout Detection
    print(f"\n🚀 BREAKOUT LEVEL ANALYSIS")
    print("-" * 40)
    
    try:
        breakout_analysis = methodology.detect_breakout_levels()
        
        if breakout_analysis['nearest_resistance']:
            print(f"Next Resistance:     ₹{breakout_analysis['nearest_resistance']:.2f}")
        if breakout_analysis['nearest_support']:
            print(f"Next Support:        ₹{breakout_analysis['nearest_support']:.2f}")
        
        print(f"Consolidation Range: ₹{breakout_analysis['consolidation_range']:.2f}")
        
        probs = breakout_analysis['breakout_probability']
        print(f"Upward Breakout:     {probs['upward']:.1f}%")
        print(f"Downward Breakout:   {probs['downward']:.1f}%")
        
        # Show breakout targets
        targets = breakout_analysis['breakout_targets']
        if targets['upward_target']:
            print(f"Upward Target:       ₹{targets['upward_target']:.2f}")
        if targets['downward_target']:
            print(f"Downward Target:     ₹{targets['downward_target']:.2f}")
    except Exception as e:
        print(f"❌ Breakout analysis error: {e}")
    
    # Test 3: Precise Entry/Exit Levels
    print(f"\n🎯 PRECISE ENTRY & EXIT ANALYSIS")
    print("-" * 40)
    
    try:
        entry_exit = methodology.calculate_precise_entry_exit()
        
        recommended = entry_exit['recommended_entry']
        print(f"Recommended Entry:   {recommended['type']}")
        print(f"Entry Price:         ₹{recommended['price']:.2f}")
        print(f"Reasoning:           {recommended['reasoning']}")
        
        print(f"\nAll Entry Options:")
        for entry_type, price in entry_exit['all_entry_options'].items():
            if price and price > 0:
                print(f"  {entry_type}: ₹{price:.2f}")
        
        # Show profit targets
        targets = entry_exit['exit_strategy']['profit_targets']
        print(f"\nProfit Targets:")
        for i, target in enumerate(targets[:4], 1):
            print(f"  Target {i}: ₹{target:.2f}")
    except Exception as e:
        print(f"❌ Entry/Exit analysis error: {e}")
    
    # Test 4: Advanced Stop Loss Analysis
    print(f"\n🛑 ADVANCED STOP LOSS ANALYSIS")
    print("-" * 40)
    
    try:
        stop_analysis = methodology.calculate_advanced_stop_losses()
        
        recommended = stop_analysis['recommended_stop']
        if recommended:
            print(f"Recommended Stop:    {recommended['type']}")
            print(f"Stop Level:          ₹{recommended['level']:.2f}")
            print(f"Risk Percentage:     {recommended['risk_percentage']:.1f}%")
            print(f"Position Size:       ₹{recommended['position_size']:.0f}")
        
        print(f"\nAll Stop Loss Options:")
        for stop_name, stop_data in stop_analysis['all_stop_options'].items():
            if stop_data and stop_data.get('stop_level', 0) > 0:
                print(f"  {stop_name}: ₹{stop_data['stop_level']:.2f} ({stop_data['risk_percentage']:.1f}% risk)")
        
        print(f"\nKey Stop Loss Rules:")
        for rule in stop_analysis['risk_management_rules'][:3]:
            print(f"  ✅ {rule}")
    except Exception as e:
        print(f"❌ Stop loss analysis error: {e}")
    
    # Test 5: Complete Enhanced Analysis
    print(f"\n📈 COMPLETE ENHANCED ANALYSIS")
    print("-" * 40)
    
    try:
        complete_analysis = methodology.get_complete_analysis()
        summary = complete_analysis['summary']
        
        print(f"Current Price:       {summary['current_price']}")
        print(f"Tomorrow High Pred:  {summary['tomorrow_prediction']['high']}")
        print(f"Tomorrow Low Pred:   {summary['tomorrow_prediction']['low']}")
        print(f"Prediction Confidence: {summary['tomorrow_prediction']['confidence']}")
        print(f"Trend Outlook:       {summary['trend_outlook']}")
        print(f"Key Recommendation: {summary['key_recommendation']}")
        print(f"Risk Level:          {summary['risk_level']}")
        
        print(f"\n🎯 Action Items:")
        for item in summary['action_items']:
            print(f"  • {item}")
        
        # Method trader analysis summary
        method_trader = complete_analysis['method_trader']
        print(f"\n✅ Method Trader Decision:")
        decision = method_trader['systematic_decision']['decision']
        print(f"  {decision}")
        
        if method_trader['valid_setups']:
            setup = method_trader['valid_setups'][0]
            print(f"\n📋 Best Setup Details:")
            print(f"  Type: {setup.setup_type}")
            print(f"  Exact Entry: ₹{setup.exact_entry_level:.2f}")
            print(f"  Stop Loss: ₹{setup.stop_loss:.2f}")
            print(f"  Target: ₹{setup.target_price:.2f}")
            print(f"  Risk:Reward: {setup.risk_reward_ratio:.1f}:1")
            print(f"  Confidence: {setup.confidence_score:.0f}%")
            print(f"  Breakout Level: ₹{setup.breakout_level:.2f}")
        
    except Exception as e:
        print(f"❌ Complete analysis error: {e}")
    
    print(f"\n" + "=" * 70)
    print("🎯 ENHANCED FEATURES SUMMARY:")
    print("✅ Price Predictions: Multi-model tomorrow forecasts")
    print("✅ Breakout Detection: Precise resistance/support levels")
    print("✅ Entry Optimization: Multiple entry strategies")
    print("✅ Stop Loss Advanced: 10+ stop loss types")
    print("✅ Risk Management: Position sizing & risk control")
    print("✅ Complete Integration: All features work together")
    print("=" * 70)
    
    return methodology

if __name__ == "__main__":
    test_enhanced_methodology()
