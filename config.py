# Configuration settings for the stock analysis application

# API Settings
ALPHA_VANTAGE_API_KEY = "your_alpha_vantage_api_key_here"  # Optional: for additional data sources

# Analysis Parameters
DEFAULT_PERIOD = "1y"  # Default data period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
DEFAULT_INTERVAL = "1d"  # Default data interval: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo

# Technical Indicators Parameters
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
BOLLINGER_PERIOD = 20
BOLLINGER_STD = 2
SMA_SHORT = 20
SMA_LONG = 50
EMA_SHORT = 12
EMA_LONG = 26

# ML Model Parameters
LSTM_SEQUENCE_LENGTH = 60
LSTM_EPOCHS = 50
LSTM_BATCH_SIZE = 32
PREDICTION_DAYS = 30

# Recommendation Thresholds
BUY_THRESHOLD = 0.7
SELL_THRESHOLD = 0.3
STRONG_BUY_THRESHOLD = 0.8
STRONG_SELL_THRESHOLD = 0.2

# Risk Management
MAX_RISK_PERCENTAGE = 2.0  # Maximum risk per trade
STOP_LOSS_PERCENTAGE = 5.0  # Stop loss percentage
TAKE_PROFIT_PERCENTAGE = 10.0  # Take profit percentage

# Dashboard Settings
REFRESH_INTERVAL = 300  # Dashboard refresh interval in seconds
CHART_HEIGHT = 600
CHART_WIDTH = 1000
