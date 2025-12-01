"""
Configuration management for the Indian stock analysis application
"""

import os
from typing import Dict, Any
from datetime import datetime


class Config:
    """Application configuration management"""
    
    # Application settings
    APP_NAME = "Indian Stock Analysis Platform"
    VERSION = "2.0.0"
    
    # Data settings
    DEFAULT_PERIOD = "6mo"
    DEFAULT_INTERVAL = "1d"
    MAX_RETRIES = 3
    TIMEOUT = 30
    
    # Chart settings
    CHART_WIDTH = 1000
    CHART_HEIGHT = 600
    
    # Analysis settings
    RSI_PERIOD = 14
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    
    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9
    
    BOLLINGER_PERIOD = 20
    BOLLINGER_STD = 2
    
    SMA_PERIODS = [20, 50, 200]
    EMA_PERIODS = [12, 26]
    
    # Indian market specific
    MARKET_OPEN_HOUR = 9
    MARKET_OPEN_MINUTE = 15
    MARKET_CLOSE_HOUR = 15
    MARKET_CLOSE_MINUTE = 30
    
    # Logging
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # File paths
    DATA_DIR = "data"
    LOGS_DIR = "logs"
    MODELS_DIR = "models"
    CHARTS_DIR = "charts"
    
    @classmethod
    def get_data_dir(cls) -> str:
        """Get data directory path"""
        return os.path.join(os.getcwd(), cls.DATA_DIR)
    
    @classmethod
    def get_logs_dir(cls) -> str:
        """Get logs directory path"""
        return os.path.join(os.getcwd(), cls.LOGS_DIR)
    
    @classmethod
    def get_models_dir(cls) -> str:
        """Get models directory path"""
        return os.path.join(os.getcwd(), cls.MODELS_DIR)
    
    @classmethod
    def get_charts_dir(cls) -> str:
        """Get charts directory path"""
        return os.path.join(os.getcwd(), cls.CHARTS_DIR)
    
    @classmethod
    def get_config(cls) -> Dict[str, Any]:
        """Get all configuration as dictionary"""
        return {
            'app_name': cls.APP_NAME,
            'version': cls.VERSION,
            'default_period': cls.DEFAULT_PERIOD,
            'default_interval': cls.DEFAULT_INTERVAL,
            'chart_width': cls.CHART_WIDTH,
            'chart_height': cls.CHART_HEIGHT,
            'rsi_period': cls.RSI_PERIOD,
            'rsi_overbought': cls.RSI_OVERBOUGHT,
            'rsi_oversold': cls.RSI_OVERSOLD,
            'macd_fast': cls.MACD_FAST,
            'macd_slow': cls.MACD_SLOW,
            'macd_signal': cls.MACD_SIGNAL,
            'bollinger_period': cls.BOLLINGER_PERIOD,
            'bollinger_std': cls.BOLLINGER_STD,
            'sma_periods': cls.SMA_PERIODS,
            'ema_periods': cls.EMA_PERIODS
        }


# Environment-based configuration
class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    LOG_LEVEL = "WARNING"


# Get configuration based on environment
def get_config() -> Config:
    """Get configuration based on environment"""
    env = os.getenv('ENVIRONMENT', 'development').lower()
    
    if env == 'production':
        return ProductionConfig()
    else:
        return DevelopmentConfig()


# Default configuration instance
config = get_config()
