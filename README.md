# Stock Analysis and Prediction Application

A comprehensive machine learning-based stock analysis application that provides candlestick pattern recognition, technical analysis, breakout detection, and buy/sell recommendations.

## Features

- **Real-time stock data fetching** using Yahoo Finance API
- **Technical indicators** (RSI, MACD, Bollinger Bands, Moving Averages, etc.)
- **Candlestick pattern recognition** (Doji, Hammer, Engulfing patterns, etc.)
- **Breakout detection** (Resistance breakouts, Support breakdowns, Volume breakouts, etc.)
- **Machine learning models** for price prediction (LSTM Neural Networks, Random Forest)
- **Buy/Sell recommendation engine** with confidence scoring
- **Interactive web dashboard** with real-time charts and breakout analysis
- **Risk assessment** and portfolio analysis
- **Historical backtesting** of strategies

## Breakout Analysis Features

The application includes comprehensive breakout detection capabilities:

### Types of Breakouts Detected:
1. **Resistance Breakouts** - Price breaking above key resistance levels
2. **Support Breakdowns** - Price breaking below key support levels  
3. **Bollinger Band Breakouts** - Price breaking out of Bollinger Bands
4. **Volume Breakouts** - Unusual volume spikes indicating strong interest
5. **Consolidation Breakouts** - Breakouts from tight trading ranges
6. **Pattern Breakouts** - Breakouts from triangles, flags, and wedges
7. **Momentum Breakouts** - Based on RSI and MACD signals
8. **Gap Breakouts** - Price gaps with follow-through

### Breakout Analysis Provides:
- **Overall Breakout Score** (0-100)
- **Breakout Direction** (Bullish/Bearish/Neutral)
- **Breakout Strength** (Very Strong/Strong/Moderate/Weak/None)
- **Success Probability** percentage
- **Specific breakout recommendations** with confidence levels
- **Visual charts** showing breakout levels and patterns

## Installation

1. Clone or download this repository
2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Streamlit Dashboard
```bash
streamlit run app.py
```

### Running Individual Analysis
```python
from stock_analyzer import StockAnalyzer

analyzer = StockAnalyzer("AAPL")
recommendation = analyzer.get_complete_analysis()
print(recommendation)
```

### Command Line Interface
```bash
# Quick analysis
python cli.py AAPL

# Detailed analysis with breakout detection
python cli.py AAPL --detailed

# Analysis for different time periods
python cli.py GOOGL --period 1y --detailed
```

## Project Structure

- `app.py` - Main Streamlit dashboard application
- `stock_analyzer.py` - Core stock analysis class
- `breakout_detector.py` - Breakout detection and analysis
- `breakout_charts.py` - Specialized breakout visualization charts
- `ml_models.py` - Machine learning models for prediction
- `technical_indicators.py` - Technical analysis indicators
- `candlestick_patterns.py` - Candlestick pattern recognition
- `data_fetcher.py` - Stock data fetching utilities
- `recommendation_engine.py` - Buy/sell recommendation logic
- `cli.py` - Command line interface
- `config.py` - Configuration settings
- `examples.ipynb` - Jupyter notebook with examples

## Breakout Analysis Example

```python
from stock_analyzer import StockAnalyzer

# Analyze a stock with breakout detection
analyzer = StockAnalyzer("TSLA", period="3mo")
results = analyzer.get_complete_analysis()

# Get breakout analysis
breakout_analysis = results['breakout_analysis']
print(f"Breakout Score: {breakout_analysis['overall_breakout_score']:.1f}/100")
print(f"Direction: {breakout_analysis['breakout_direction']}")
print(f"Probability: {breakout_analysis['breakout_probability']:.1%}")

# Check for specific breakouts
if breakout_analysis['resistance_breakouts']['detected']:
    print("🚀 Resistance breakout detected!")
    
if breakout_analysis['volume_breakouts']['detected']:
    print("📊 Volume breakout detected!")
```

## Supported Stock Symbols

Any valid stock symbol from Yahoo Finance (e.g., AAPL, GOOGL, MSFT, TSLA, etc.)

## Dashboard Features

The Streamlit web application provides:
- **Interactive price charts** with breakout levels marked
- **Breakout analysis dashboard** with scores and probabilities
- **Real-time breakout alerts** and recommendations
- **Support/resistance level visualization**
- **Volume analysis** with breakout confirmation
- **Multiple timeframe analysis**
- **Export capabilities** for analysis results

## Disclaimer

This application is for educational and research purposes only. Breakout analysis and trading recommendations should not be used as the sole basis for investment decisions. Always consult with a financial advisor and do your own research before making investment decisions. Past performance does not guarantee future results.
