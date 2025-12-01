"""
Candlestick pattern recognition for Indian stock markets
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import warnings

warnings.filterwarnings('ignore')


class PatternRecognizer:
    """Candlestick pattern recognition and analysis"""
    
    def __init__(self):
        self.required_columns = ['Open', 'High', 'Low', 'Close']
        self.patterns = {
            'hammer': self.is_hammer,
            'hanging_man': self.is_hanging_man,
            'doji': self.is_doji,
            'bullish_engulfing': self.is_bullish_engulfing,
            'bearish_engulfing': self.is_bearish_engulfing,
            'morning_star': self.is_morning_star,
            'evening_star': self.is_evening_star,
            'shooting_star': self.is_shooting_star,
            'inverted_hammer': self.is_inverted_hammer,
            'dark_cloud_cover': self.is_dark_cloud_cover,
            'piercing_line': self.is_piercing_line
        }
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """Validate that DataFrame has required columns"""
        if df.empty:
            return False
        
        missing_cols = [col for col in self.required_columns if col not in df.columns]
        if missing_cols:
            print(f"Missing columns for pattern analysis: {missing_cols}")
            return False
        
        return True
    
    def get_candle_properties(self, row: pd.Series) -> Dict[str, float]:
        """Get candle properties for pattern recognition"""
        open_price = row['Open']
        high_price = row['High']
        low_price = row['Low']
        close_price = row['Close']
        
        body = abs(close_price - open_price)
        upper_shadow = high_price - max(open_price, close_price)
        lower_shadow = min(open_price, close_price) - low_price
        total_range = high_price - low_price
        
        return {
            'body': body,
            'upper_shadow': upper_shadow,
            'lower_shadow': lower_shadow,
            'total_range': total_range,
            'is_bullish': close_price > open_price,
            'is_bearish': close_price < open_price,
            'body_ratio': body / total_range if total_range > 0 else 0,
            'upper_shadow_ratio': upper_shadow / total_range if total_range > 0 else 0,
            'lower_shadow_ratio': lower_shadow / total_range if total_range > 0 else 0
        }
    
    def is_hammer(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Hammer pattern"""
        if index < 1 or index >= len(df):
            return False
        
        current = self.get_candle_properties(df.iloc[index])
        
        # Hammer criteria
        return (
            current['lower_shadow'] >= 2 * current['body'] and
            current['upper_shadow'] <= current['body'] * 0.1 and
            current['body_ratio'] <= 0.3 and
            current['lower_shadow_ratio'] >= 0.6
        )
    
    def is_hanging_man(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Hanging Man pattern"""
        if index < 1 or index >= len(df):
            return False
        
        current = self.get_candle_properties(df.iloc[index])
        prev_close = df.iloc[index-1]['Close']
        current_close = df.iloc[index]['Close']
        
        # Hanging man criteria (similar to hammer but in uptrend)
        return (
            current['lower_shadow'] >= 2 * current['body'] and
            current['upper_shadow'] <= current['body'] * 0.1 and
            current['body_ratio'] <= 0.3 and
            current_close > prev_close  # In uptrend
        )
    
    def is_doji(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Doji pattern"""
        if index >= len(df):
            return False
        
        current = self.get_candle_properties(df.iloc[index])
        
        # Doji criteria
        return current['body_ratio'] <= 0.1
    
    def is_bullish_engulfing(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Bullish Engulfing pattern"""
        if index < 1 or index >= len(df):
            return False
        
        prev = df.iloc[index-1]
        current = df.iloc[index]
        
        prev_props = self.get_candle_properties(prev)
        current_props = self.get_candle_properties(current)
        
        # Bullish engulfing criteria
        return (
            prev_props['is_bearish'] and
            current_props['is_bullish'] and
            current['Open'] < prev['Close'] and
            current['Close'] > prev['Open']
        )
    
    def is_bearish_engulfing(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Bearish Engulfing pattern"""
        if index < 1 or index >= len(df):
            return False
        
        prev = df.iloc[index-1]
        current = df.iloc[index]
        
        prev_props = self.get_candle_properties(prev)
        current_props = self.get_candle_properties(current)
        
        # Bearish engulfing criteria
        return (
            prev_props['is_bullish'] and
            current_props['is_bearish'] and
            current['Open'] > prev['Close'] and
            current['Close'] < prev['Open']
        )
    
    def is_morning_star(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Morning Star pattern"""
        if index < 2 or index >= len(df):
            return False
        
        first = df.iloc[index-2]
        second = df.iloc[index-1]
        third = df.iloc[index]
        
        first_props = self.get_candle_properties(first)
        second_props = self.get_candle_properties(second)
        third_props = self.get_candle_properties(third)
        
        # Morning star criteria
        return (
            first_props['is_bearish'] and
            second_props['body_ratio'] <= 0.3 and  # Small body (star)
            third_props['is_bullish'] and
            third['Close'] > (first['Open'] + first['Close']) / 2  # Bullish confirmation
        )
    
    def is_evening_star(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Evening Star pattern"""
        if index < 2 or index >= len(df):
            return False
        
        first = df.iloc[index-2]
        second = df.iloc[index-1]
        third = df.iloc[index]
        
        first_props = self.get_candle_properties(first)
        second_props = self.get_candle_properties(second)
        third_props = self.get_candle_properties(third)
        
        # Evening star criteria
        return (
            first_props['is_bullish'] and
            second_props['body_ratio'] <= 0.3 and  # Small body (star)
            third_props['is_bearish'] and
            third['Close'] < (first['Open'] + first['Close']) / 2  # Bearish confirmation
        )
    
    def is_shooting_star(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Shooting Star pattern"""
        if index >= len(df):
            return False
        
        current = self.get_candle_properties(df.iloc[index])
        
        # Shooting star criteria
        return (
            current['upper_shadow'] >= 2 * current['body'] and
            current['lower_shadow'] <= current['body'] * 0.1 and
            current['body_ratio'] <= 0.3 and
            current['upper_shadow_ratio'] >= 0.6
        )
    
    def is_inverted_hammer(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Inverted Hammer pattern"""
        if index < 1 or index >= len(df):
            return False
        
        current = self.get_candle_properties(df.iloc[index])
        prev_close = df.iloc[index-1]['Close']
        current_close = df.iloc[index]['Close']
        
        # Inverted hammer criteria (similar to shooting star but in downtrend)
        return (
            current['upper_shadow'] >= 2 * current['body'] and
            current['lower_shadow'] <= current['body'] * 0.1 and
            current['body_ratio'] <= 0.3 and
            current_close < prev_close  # In downtrend
        )
    
    def is_dark_cloud_cover(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Dark Cloud Cover pattern"""
        if index < 1 or index >= len(df):
            return False
        
        prev = df.iloc[index-1]
        current = df.iloc[index]
        
        prev_props = self.get_candle_properties(prev)
        current_props = self.get_candle_properties(current)
        
        # Dark cloud cover criteria
        return (
            prev_props['is_bullish'] and
            current_props['is_bearish'] and
            current['Open'] > prev['High'] and
            current['Close'] < (prev['Open'] + prev['Close']) / 2
        )
    
    def is_piercing_line(self, df: pd.DataFrame, index: int) -> bool:
        """Detect Piercing Line pattern"""
        if index < 1 or index >= len(df):
            return False
        
        prev = df.iloc[index-1]
        current = df.iloc[index]
        
        prev_props = self.get_candle_properties(prev)
        current_props = self.get_candle_properties(current)
        
        # Piercing line criteria
        return (
            prev_props['is_bearish'] and
            current_props['is_bullish'] and
            current['Open'] < prev['Low'] and
            current['Close'] > (prev['Open'] + prev['Close']) / 2
        )
    
    def detect_patterns(self, df: pd.DataFrame) -> Dict[str, List[Dict[str, Any]]]:
        """Detect all candlestick patterns in the DataFrame"""
        if not self.validate_data(df):
            return {}
        
        pattern_results = {}
        
        for pattern_name, pattern_func in self.patterns.items():
            pattern_results[pattern_name] = []
            
            for i in range(len(df)):
                try:
                    if pattern_func(df, i):
                        pattern_results[pattern_name].append({
                            'index': i,
                            'date': df.iloc[i].get('Date', i),
                            'price': df.iloc[i]['Close'],
                            'strength': self._get_pattern_strength(df, i, pattern_name)
                        })
                except Exception as e:
                    continue
        
        return pattern_results
    
    def _get_pattern_strength(self, df: pd.DataFrame, index: int, pattern_name: str) -> str:
        """Get pattern strength based on volume and price action"""
        if index >= len(df) or 'Volume' not in df.columns:
            return "Medium"
        
        current_volume = df.iloc[index]['Volume']
        avg_volume = df['Volume'].tail(20).mean()
        
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1
        
        if volume_ratio > 1.5:
            return "Strong"
        elif volume_ratio < 0.7:
            return "Weak"
        else:
            return "Medium"
    
    def get_recent_patterns(self, df: pd.DataFrame, days: int = 10) -> Dict[str, Any]:
        """Get patterns detected in recent days"""
        if not self.validate_data(df) or len(df) < days:
            return {"patterns": [], "total_count": 0}
        
        recent_df = df.tail(days)
        all_patterns = self.detect_patterns(df)
        
        recent_patterns = []
        
        for pattern_name, occurrences in all_patterns.items():
            for occurrence in occurrences:
                if occurrence['index'] >= len(df) - days:
                    recent_patterns.append({
                        'pattern': pattern_name,
                        'date': occurrence['date'],
                        'price': occurrence['price'],
                        'strength': occurrence['strength'],
                        'bullish': pattern_name in ['hammer', 'bullish_engulfing', 'morning_star', 'piercing_line', 'inverted_hammer'],
                        'bearish': pattern_name in ['hanging_man', 'bearish_engulfing', 'evening_star', 'shooting_star', 'dark_cloud_cover']
                    })
        
        # Sort by date (most recent first)
        recent_patterns.sort(key=lambda x: x['date'], reverse=True)
        
        return {
            "patterns": recent_patterns,
            "total_count": len(recent_patterns),
            "bullish_count": sum(1 for p in recent_patterns if p['bullish']),
            "bearish_count": sum(1 for p in recent_patterns if p['bearish'])
        }
    
    def get_pattern_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get overall pattern analysis summary"""
        if not self.validate_data(df):
            return {"error": "Invalid data for pattern analysis"}
        
        all_patterns = self.detect_patterns(df)
        recent_patterns = self.get_recent_patterns(df, 30)
        
        # Count pattern types
        bullish_patterns = ['hammer', 'bullish_engulfing', 'morning_star', 'piercing_line', 'inverted_hammer']
        bearish_patterns = ['hanging_man', 'bearish_engulfing', 'evening_star', 'shooting_star', 'dark_cloud_cover']
        
        bullish_count = sum(len(all_patterns.get(pattern, [])) for pattern in bullish_patterns)
        bearish_count = sum(len(all_patterns.get(pattern, [])) for pattern in bearish_patterns)
        neutral_count = len(all_patterns.get('doji', []))
        
        return {
            "total_patterns": bullish_count + bearish_count + neutral_count,
            "bullish_patterns": bullish_count,
            "bearish_patterns": bearish_count,
            "neutral_patterns": neutral_count,
            "recent_patterns": recent_patterns,
            "most_common_pattern": max(all_patterns.keys(), key=lambda k: len(all_patterns[k])) if all_patterns else None,
            "pattern_distribution": {pattern: len(occurrences) for pattern, occurrences in all_patterns.items()}
        }


# Utility functions for backward compatibility
def detect_candlestick_patterns(df: pd.DataFrame) -> Dict[str, List[Dict[str, Any]]]:
    """Detect candlestick patterns - backward compatibility"""
    recognizer = PatternRecognizer()
    return recognizer.detect_patterns(df)


def get_pattern_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """Get pattern analysis - backward compatibility"""
    recognizer = PatternRecognizer()
    return recognizer.get_pattern_summary(df)
