"""
Technical analysis indicators and calculations for Indian stock markets
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Tuple
import talib
import warnings

warnings.filterwarnings('ignore')


class TechnicalAnalyzer:
    """Technical analysis and indicator calculations"""
    
    def __init__(self):
        self.required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """Validate that DataFrame has required columns"""
        if df.empty:
            return False
        
        missing_cols = [col for col in self.required_columns if col not in df.columns]
        if missing_cols:
            print(f"Missing columns: {missing_cols}")
            return False
        
        return True
    
    def calculate_sma(self, df: pd.DataFrame, periods: list = [20, 50, 200]) -> pd.DataFrame:
        """Calculate Simple Moving Averages"""
        if not self.validate_data(df):
            return df
        
        df_copy = df.copy()
        
        for period in periods:
            if len(df_copy) >= period:
                df_copy[f'SMA_{period}'] = df_copy['Close'].rolling(window=period).mean()
        
        return df_copy
    
    def calculate_ema(self, df: pd.DataFrame, periods: list = [12, 26]) -> pd.DataFrame:
        """Calculate Exponential Moving Averages"""
        if not self.validate_data(df):
            return df
        
        df_copy = df.copy()
        
        for period in periods:
            if len(df_copy) >= period:
                df_copy[f'EMA_{period}'] = df_copy['Close'].ewm(span=period).mean()
        
        return df_copy
    
    def calculate_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """Calculate Relative Strength Index"""
        if not self.validate_data(df) or len(df) < period:
            return df
        
        df_copy = df.copy()
        df_copy['RSI'] = talib.RSI(df_copy['Close'].values, timeperiod=period)
        
        return df_copy
    
    def calculate_macd(self, df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        if not self.validate_data(df) or len(df) < slow:
            return df
        
        df_copy = df.copy()
        
        macd, macd_signal, macd_hist = talib.MACD(
            df_copy['Close'].values, 
            fastperiod=fast, 
            slowperiod=slow, 
            signalperiod=signal
        )
        df_copy['MACD'] = macd
        df_copy['MACD_Signal'] = macd_signal
        df_copy['MACD_Histogram'] = macd_hist
        
        return df_copy
    
    def calculate_bollinger_bands(self, df: pd.DataFrame, period: int = 20, std_dev: int = 2) -> pd.DataFrame:
        """Calculate Bollinger Bands"""
        if not self.validate_data(df) or len(df) < period:
            return df
        
        df_copy = df.copy()
        
        try:
            bb_upper, bb_middle, bb_lower = talib.BBANDS(
                df_copy['Close'].values, 
                timeperiod=period, 
                nbdevup=std_dev, 
                nbdevdn=std_dev
            )
            df_copy['BB_Upper'] = bb_upper
            df_copy['BB_Middle'] = bb_middle
            df_copy['BB_Lower'] = bb_lower
        except:
            # Fallback calculation
            sma = df_copy['Close'].rolling(window=period).mean()
            std = df_copy['Close'].rolling(window=period).std()
            
            df_copy['BB_Upper'] = sma + (std * std_dev)
            df_copy['BB_Middle'] = sma
            df_copy['BB_Lower'] = sma - (std * std_dev)
        
        return df_copy
    
    def calculate_volume_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate volume-based indicators"""
        if not self.validate_data(df):
            return df
        
        df_copy = df.copy()
        
        # Volume Moving Average
        df_copy['Volume_MA'] = df_copy['Volume'].rolling(window=20).mean()
        
        # On Balance Volume (OBV)
        try:
            df_copy['OBV'] = talib.OBV(df_copy['Close'].values, df_copy['Volume'].values)
        except:
            # Fallback calculation
            obv = [0]
            for i in range(1, len(df_copy)):
                if df_copy['Close'].iloc[i] > df_copy['Close'].iloc[i-1]:
                    obv.append(obv[-1] + df_copy['Volume'].iloc[i])
                elif df_copy['Close'].iloc[i] < df_copy['Close'].iloc[i-1]:
                    obv.append(obv[-1] - df_copy['Volume'].iloc[i])
                else:
                    obv.append(obv[-1])
            df_copy['OBV'] = obv
        
        # Volume Rate of Change
        df_copy['Volume_ROC'] = df_copy['Volume'].pct_change(periods=10) * 100
        
        return df_copy
    
    def calculate_momentum_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate momentum indicators"""
        if not self.validate_data(df):
            return df
        
        df_copy = df.copy()
        
        # Stochastic Oscillator
        try:
            slowk, slowd = talib.STOCH(
                df_copy['High'].values,
                df_copy['Low'].values,
                df_copy['Close'].values
            )
            df_copy['Stoch_K'] = slowk
            df_copy['Stoch_D'] = slowd
        except:
            # Fallback calculation
            lowest_low = df_copy['Low'].rolling(window=14).min()
            highest_high = df_copy['High'].rolling(window=14).max()
            k_percent = ((df_copy['Close'] - lowest_low) / (highest_high - lowest_low)) * 100
            df_copy['Stoch_K'] = k_percent.rolling(window=3).mean()
            df_copy['Stoch_D'] = df_copy['Stoch_K'].rolling(window=3).mean()
        
        # Williams %R
        try:
            df_copy['Williams_R'] = talib.WILLR(
                df_copy['High'].values,
                df_copy['Low'].values,
                df_copy['Close'].values
            )
        except:
            # Fallback calculation
            highest_high = df_copy['High'].rolling(window=14).max()
            lowest_low = df_copy['Low'].rolling(window=14).min()
            df_copy['Williams_R'] = ((highest_high - df_copy['Close']) / (highest_high - lowest_low)) * -100
        
        # Rate of Change
        df_copy['ROC'] = df_copy['Close'].pct_change(periods=10) * 100
        
        return df_copy
    
    def calculate_volatility_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate volatility indicators"""
        if not self.validate_data(df):
            return df
        
        df_copy = df.copy()
        
        # Average True Range (ATR)
        try:
            df_copy['ATR'] = talib.ATR(
                df_copy['High'].values,
                df_copy['Low'].values,
                df_copy['Close'].values
            )
        except:
            # Fallback calculation
            high_low = df_copy['High'] - df_copy['Low']
            high_close = np.abs(df_copy['High'] - df_copy['Close'].shift())
            low_close = np.abs(df_copy['Low'] - df_copy['Close'].shift())
            
            true_range = np.maximum(high_low, np.maximum(high_close, low_close))
            df_copy['ATR'] = true_range.rolling(window=14).mean()
        
        # Historical Volatility
        df_copy['Historical_Volatility'] = df_copy['Close'].pct_change().rolling(window=20).std() * np.sqrt(252) * 100
        
        return df_copy
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators"""
        if not self.validate_data(df):
            return df
        
        # Apply all indicator calculations
        df_analyzed = df.copy()
        df_analyzed = self.calculate_sma(df_analyzed)
        df_analyzed = self.calculate_ema(df_analyzed)
        df_analyzed = self.calculate_rsi(df_analyzed)
        df_analyzed = self.calculate_macd(df_analyzed)
        df_analyzed = self.calculate_bollinger_bands(df_analyzed)
        df_analyzed = self.calculate_volume_indicators(df_analyzed)
        df_analyzed = self.calculate_momentum_indicators(df_analyzed)
        df_analyzed = self.calculate_volatility_indicators(df_analyzed)
        
        return df_analyzed
    
    def get_technical_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get technical analysis summary"""
        if not self.validate_data(df) or len(df) < 50:
            return {"error": "Insufficient data for technical analysis"}
        
        # Calculate indicators
        df_analyzed = self.calculate_all_indicators(df)
        latest = df_analyzed.iloc[-1]
        
        summary = {
            "current_price": latest['Close'],
            "change": latest['Close'] - df_analyzed.iloc[-2]['Close'],
            "change_percent": ((latest['Close'] - df_analyzed.iloc[-2]['Close']) / df_analyzed.iloc[-2]['Close']) * 100,
            "volume": latest['Volume'],
            "volume_avg": df_analyzed['Volume'].tail(20).mean()
        }
        
        # Moving averages
        if 'SMA_20' in df_analyzed.columns:
            summary['sma_20'] = latest.get('SMA_20', 'N/A')
            summary['sma_50'] = latest.get('SMA_50', 'N/A')
            summary['sma_200'] = latest.get('SMA_200', 'N/A')
        
        # RSI
        if 'RSI' in df_analyzed.columns:
            rsi = latest.get('RSI', 50)
            summary['rsi'] = rsi
            if rsi > 70:
                summary['rsi_signal'] = "Overbought"
            elif rsi < 30:
                summary['rsi_signal'] = "Oversold"
            else:
                summary['rsi_signal'] = "Neutral"
        
        # MACD
        if 'MACD' in df_analyzed.columns:
            summary['macd'] = latest.get('MACD', 0)
            summary['macd_signal'] = latest.get('MACD_Signal', 0)
            summary['macd_histogram'] = latest.get('MACD_Histogram', 0)
        
        # Bollinger Bands
        if 'BB_Upper' in df_analyzed.columns:
            summary['bb_upper'] = latest.get('BB_Upper', 0)
            summary['bb_lower'] = latest.get('BB_Lower', 0)
            
            if latest['Close'] > latest.get('BB_Upper', 0):
                summary['bb_signal'] = "Above Upper Band"
            elif latest['Close'] < latest.get('BB_Lower', 0):
                summary['bb_signal'] = "Below Lower Band"
            else:
                summary['bb_signal'] = "Within Bands"
        
        return summary
    
    def get_support_resistance(self, df: pd.DataFrame, window: int = 20) -> Dict[str, list]:
        """Calculate support and resistance levels"""
        if not self.validate_data(df) or len(df) < window * 2:
            return {"support": [], "resistance": []}
        
        # Find local minima (support) and maxima (resistance)
        highs = df['High'].rolling(window=window, center=True).max()
        lows = df['Low'].rolling(window=window, center=True).min()
        
        resistance_levels = []
        support_levels = []
        
        for i in range(window, len(df) - window):
            if df['High'].iloc[i] == highs.iloc[i]:
                resistance_levels.append(df['High'].iloc[i])
            
            if df['Low'].iloc[i] == lows.iloc[i]:
                support_levels.append(df['Low'].iloc[i])
        
        # Remove duplicates and sort
        resistance_levels = sorted(list(set(resistance_levels)), reverse=True)[:5]
        support_levels = sorted(list(set(support_levels)))[:5]
        
        return {
            "resistance": resistance_levels,
            "support": support_levels
        }


# Utility functions for backward compatibility
def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate technical indicators - backward compatibility"""
    analyzer = TechnicalAnalyzer()
    return analyzer.calculate_all_indicators(df)


def get_technical_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """Get technical analysis - backward compatibility"""
    analyzer = TechnicalAnalyzer()
    return analyzer.get_technical_summary(df)
