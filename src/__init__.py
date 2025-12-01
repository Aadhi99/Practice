"""
Indian Stock Analysis Platform
A comprehensive stock analysis platform for Indian markets (NSE/BSE)
"""

import warnings
warnings.filterwarnings('ignore')

__version__ = "1.0.0"
__author__ = "Indian Stock Analysis Team"
__description__ = "Professional Indian Stock Analysis Platform with AI/ML predictions"

# Core imports for easy access - with error handling to prevent import warnings
try:
    from .core.analyzer import StockAnalyzer
except ImportError:
    StockAnalyzer = None

try:
    from .data.fetcher import DataFetcher
except ImportError:
    DataFetcher = None

try:
    from .utils.config import Config
except ImportError:
    Config = None

__all__ = ['StockAnalyzer', 'DataFetcher', 'Config']
