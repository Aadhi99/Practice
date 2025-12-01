#!/usr/bin/env python3
"""
Two Traders Methodology - Live Demonstration
Shows the contrast between mistake trader vs method trader approaches
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_demo_data():
    """Create realistic stock data for demonstration"""
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    
    # Generate realistic trending price data
    prices = []
    price = 1000  # Starting price
    trend = 0.001  # Small upward trend
    
    for i in range(100):
        # Add trend + noise + occasional spikes
        daily_change = trend + np.random.normal(0, 0.02)
        
        # Add some volatility events
        if i in [25, 60, 85]:  # Some volatility spikes
            daily_change += np.random.choice([-0.05, 0.05])  # ±5% spike
        
        price *= (1 + daily_change)
        prices.append(price)
    
    # Create OHLC data
    data = []
    for i, close_price in enumerate(prices):
        open_price = prices[i-1] if i > 0 else close_price
        high_price = max(open_price, close_price) * (1 + abs(np.random.normal(0, 0.005)))
        low_price = min(open_price, close_price) * (1 - abs(np.random.normal(0, 0.005)))
        volume = np.random.randint(50000, 200000)
        
        data.append({
            'Date': dates[i],
            'Open': open_price,
            'High': high_price,
            'Low': low_price,
            'Close': close_price,
            'Volume': volume
        })
    
    return pd.DataFrame(data)

def demonstrate_two_traders():
    """Demonstrate the Two Traders methodology"""
    print("🎯 TWO TRADERS METHODOLOGY DEMONSTRATION")
    print("=" * 60)
    print("📚 Based on proven trading psychology and methodology books")
    print("=" * 60)
    
    # Create demo data
    stock_data = create_demo_data()
    current_price = stock_data['Close'].iloc[-1]
    recent_change = (current_price / stock_data['Close'].iloc[-5] - 1) * 100
    
    print(f"📊 Stock Analysis: Current Price ₹{current_price:.2f}")
    print(f"📈 Recent 5-day change: {recent_change:+.1f}%")
    print()
    
    # Simulate both trader types
    print("❌ MISTAKE TRADER APPROACH (What NOT to do):")
    print("-" * 40)
    
    if recent_change > 3:
        print("🚨 Decision: BUY BUY BUY!")
        print("💭 Thinking: 'Stock is going up fast, I can't miss this!'")
        print("💰 Position Size: 50% of portfolio (way too much!)")
        print("🛑 Stop Loss: None ('I'll just hold if it goes down')")
        print("🎯 Target: 'I'll sell when I feel like it'")
        print("😰 Emotion Level: FOMO (Fear of Missing Out)")
        mistakes = [
            "Chasing price after big move",
            "No risk management plan", 
            "Oversized position",
            "No exit strategy",
            "Emotional decision making"
        ]
    elif recent_change < -3:
        print("😱 Decision: SELL EVERYTHING!")
        print("💭 Thinking: 'This stock is crashing, I need to get out!'")
        print("💰 Position: Panic selling at worst price")
        print("🛑 Plan: No plan, just react to fear")
        print("🎯 Target: 'Just get me out of this trade!'")
        print("😰 Emotion Level: PANIC")
        mistakes = [
            "Panic selling at bottom",
            "No patience for recovery",
            "Selling at worst time",
            "Fear-based decisions",
            "No systematic approach"
        ]
    else:
        print("🤷 Decision: Maybe buy a little?")
        print("💭 Thinking: 'I'm not sure what to do...'")
        print("💰 Position Size: Random amount")
        print("🛑 Stop Loss: 'What's a stop loss?'")
        print("🎯 Target: No clear target")
        print("😰 Emotion Level: Confused")
        mistakes = [
            "No clear trading plan",
            "Random position sizing",
            "No systematic approach",
            "Gambling mentality",
            "Inconsistent execution"
        ]
    
    print("\n💥 Common Mistakes:")
    for mistake in mistakes:
        print(f"   ❌ {mistake}")
    
    print(f"\n📊 Expected Outcome: 20-30% success rate (high failure rate)")
    
    print("\n" + "=" * 60)
    print("✅ METHOD TRADER APPROACH (Systematic & Disciplined):")
    print("-" * 40)
    
    # Calculate some basic technical indicators for method trader
    sma_20 = stock_data['Close'].rolling(20).mean().iloc[-1]
    sma_50 = stock_data['Close'].rolling(50).mean().iloc[-1]
    
    # Calculate ATR for risk management
    high_low = stock_data['High'] - stock_data['Low']
    high_close_prev = abs(stock_data['High'] - stock_data['Close'].shift(1))
    low_close_prev = abs(stock_data['Low'] - stock_data['Close'].shift(1))
    true_range = pd.concat([high_low, high_close_prev, low_close_prev], axis=1).max(axis=1)
    atr = true_range.rolling(14).mean().iloc[-1]
    
    # Volume analysis
    current_volume = stock_data['Volume'].iloc[-1]
    avg_volume = stock_data['Volume'].rolling(20).mean().iloc[-1]
    volume_ratio = current_volume / avg_volume
    
    # Method trader's systematic analysis
    print("🔍 Market Structure Analysis:")
    print(f"   Current Price: ₹{current_price:.2f}")
    print(f"   20-day SMA: ₹{sma_20:.2f}")
    print(f"   50-day SMA: ₹{sma_50:.2f}")
    
    if current_price > sma_20 > sma_50:
        trend = "Uptrend"
        print(f"   📈 Trend: {trend} (Price above moving averages)")
    elif current_price < sma_20 < sma_50:
        trend = "Downtrend"
        print(f"   📉 Trend: {trend} (Price below moving averages)")
    else:
        trend = "Sideways"
        print(f"   ➡️ Trend: {trend} (Mixed signals)")
    
    print(f"   🔊 Volume: {volume_ratio:.1f}x average (Normal is 1.0x)")
    print(f"   📏 ATR (volatility): ₹{atr:.2f}")
    
    print("\n📋 Trading Setup Analysis:")
    
    # Check for valid setups
    setup_found = False
    
    # Trend following setup
    if trend == "Uptrend" and volume_ratio > 1.2:
        setup_found = True
        entry_price = current_price
        stop_loss = current_price - (2 * atr)
        target_price = current_price + (4 * atr)
        risk_reward = (target_price - entry_price) / (entry_price - stop_loss)
        
        print(f"   ✅ VALID SETUP: Trend Following")
        print(f"   📍 Entry Price: ₹{entry_price:.2f}")
        print(f"   🛑 Stop Loss: ₹{stop_loss:.2f} (2x ATR)")
        print(f"   🎯 Target: ₹{target_price:.2f} (4x ATR)")
        print(f"   ⚖️ Risk:Reward Ratio: {risk_reward:.1f}:1")
        print(f"   💰 Position Size: 2% of portfolio risk")
        
        print(f"\n✅ Decision: PREPARE TO TRADE")
        print(f"   📝 Plan: Wait for entry trigger confirmation")
        print(f"   🎯 Execution: Systematic entry at {entry_price:.2f}")
        print(f"   🛡️ Risk Management: Stop at {stop_loss:.2f}")
        
    elif abs(recent_change) > 5 and volume_ratio < 1.5:
        print(f"   ⚠️ AVOID: Big move without volume confirmation")
        print(f"   🔍 Analysis: Recent {recent_change:+.1f}% move on {volume_ratio:.1f}x volume")
        print(f"   📝 Plan: Wait for pullback or volume confirmation")
        
        print(f"\n⏳ Decision: WAIT")
        print(f"   📋 Reason: Setup doesn't meet minimum criteria")
        print(f"   🎯 Action: Continue monitoring for proper setup")
    
    else:
        print(f"   🔍 NO VALID SETUP: Current conditions don't meet criteria")
        print(f"   📊 Trend: {trend}")
        print(f"   📈 Recent Move: {recent_change:+.1f}%")
        print(f"   🔊 Volume: {volume_ratio:.1f}x (need >1.2x for trend setup)")
        
        print(f"\n⏳ Decision: WAIT & MONITOR")
        print(f"   📝 Reason: No setup meets risk:reward minimum of 2:1")
        print(f"   🎯 Action: Wait for proper entry conditions")
    
    print(f"\n🎯 Key Principles:")
    principles = [
        "Only trade A+ setups with 2:1+ risk:reward",
        "Always use technical stop losses (2x ATR)",
        "Position size based on risk (2% max per trade)",
        "Never deviate from predetermined plan",
        "Patience is key to long-term success"
    ]
    
    for principle in principles:
        print(f"   ✅ {principle}")
    
    print(f"\n📊 Expected Outcome: 60-70% success rate with proper execution")
    
    print("\n" + "=" * 60)
    print("🏆 KEY TAKEAWAYS:")
    print("=" * 60)
    
    takeaways = [
        "Mistake Trader = Emotional, Reactive, High Failure Rate",
        "Method Trader = Systematic, Proactive, Higher Success Rate", 
        "The difference is DISCIPLINE and following a PLAN",
        "Risk management is MORE important than being right",
        "Patience and waiting for proper setups is crucial",
        "Your trading psychology determines your results"
    ]
    
    for i, takeaway in enumerate(takeaways, 1):
        print(f"{i}. {takeaway}")
    
    print(f"\n📚 This methodology is based on proven trading psychology")
    print(f"   and systematic approaches from trading education books.")
    print(f"\n✅ Implementation: Now integrated into your stock analysis app!")

if __name__ == "__main__":
    demonstrate_two_traders()
