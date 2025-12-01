import pandas as pd
import numpy as np
from typing import Dict, List, Tuple

class CandlestickPatterns:
    """Class to identify candlestick patterns"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.identify_all_patterns()
    
    def identify_all_patterns(self):
        """Identify all candlestick patterns"""
        self.identify_doji()
        self.identify_hammer()
        self.identify_hanging_man()
        self.identify_engulfing()
        self.identify_harami()
        self.identify_shooting_star()
        self.identify_morning_star()
        self.identify_evening_star()
        self.identify_three_white_soldiers()
        self.identify_three_black_crows()
        self.identify_spinning_top()
        self.identify_marubozu()
    
    def body_size(self, index: int) -> float:
        """Calculate the body size of a candlestick"""
        return abs(self.data.iloc[index]['Close'] - self.data.iloc[index]['Open'])
    
    def upper_shadow(self, index: int) -> float:
        """Calculate the upper shadow of a candlestick"""
        row = self.data.iloc[index]
        return row['High'] - max(row['Open'], row['Close'])
    
    def lower_shadow(self, index: int) -> float:
        """Calculate the lower shadow of a candlestick"""
        row = self.data.iloc[index]
        return min(row['Open'], row['Close']) - row['Low']
    
    def is_bullish(self, index: int) -> bool:
        """Check if candlestick is bullish (close > open)"""
        row = self.data.iloc[index]
        return row['Close'] > row['Open']
    
    def is_bearish(self, index: int) -> bool:
        """Check if candlestick is bearish (close < open)"""
        row = self.data.iloc[index]
        return row['Close'] < row['Open']
    
    def average_body_size(self, periods: int = 10) -> float:
        """Calculate average body size over the last n periods"""
        recent_data = self.data.tail(periods)
        return abs(recent_data['Close'] - recent_data['Open']).mean()
    
    def identify_doji(self):
        """Identify Doji patterns"""
        doji = []
        avg_body = self.average_body_size()
        
        for i in range(len(self.data)):
            body = self.body_size(i)
            total_range = self.data.iloc[i]['High'] - self.data.iloc[i]['Low']
            
            # Doji: very small body relative to the range
            if body <= 0.1 * total_range and total_range > 0:
                doji.append(True)
            else:
                doji.append(False)
        
        self.data['Doji'] = doji
    
    def identify_hammer(self):
        """Identify Hammer patterns"""
        hammer = []
        
        for i in range(len(self.data)):
            body = self.body_size(i)
            lower_shadow = self.lower_shadow(i)
            upper_shadow = self.upper_shadow(i)
            total_range = self.data.iloc[i]['High'] - self.data.iloc[i]['Low']
            
            # Hammer: small body, long lower shadow, small upper shadow
            if (lower_shadow >= 2 * body and 
                upper_shadow <= 0.5 * body and 
                total_range > 0):
                hammer.append(True)
            else:
                hammer.append(False)
        
        self.data['Hammer'] = hammer
    
    def identify_hanging_man(self):
        """Identify Hanging Man patterns"""
        hanging_man = []
        
        for i in range(len(self.data)):
            body = self.body_size(i)
            lower_shadow = self.lower_shadow(i)
            upper_shadow = self.upper_shadow(i)
            
            # Hanging Man: similar to hammer but appears at top of uptrend
            if (lower_shadow >= 2 * body and 
                upper_shadow <= 0.5 * body and
                i > 0):  # Need previous candle to confirm trend
                # Check if we're in an uptrend (simplified)
                if self.data.iloc[i-1]['Close'] > self.data.iloc[max(0, i-5)]['Close']:
                    hanging_man.append(True)
                else:
                    hanging_man.append(False)
            else:
                hanging_man.append(False)
        
        self.data['Hanging_Man'] = hanging_man
    
    def identify_engulfing(self):
        """Identify Bullish and Bearish Engulfing patterns"""
        bullish_engulfing = []
        bearish_engulfing = []
        
        for i in range(len(self.data)):
            if i == 0:
                bullish_engulfing.append(False)
                bearish_engulfing.append(False)
                continue
            
            current = self.data.iloc[i]
            previous = self.data.iloc[i-1]
            
            # Bullish Engulfing
            if (self.is_bearish(i-1) and self.is_bullish(i) and
                current['Open'] < previous['Close'] and
                current['Close'] > previous['Open']):
                bullish_engulfing.append(True)
            else:
                bullish_engulfing.append(False)
            
            # Bearish Engulfing
            if (self.is_bullish(i-1) and self.is_bearish(i) and
                current['Open'] > previous['Close'] and
                current['Close'] < previous['Open']):
                bearish_engulfing.append(True)
            else:
                bearish_engulfing.append(False)
        
        self.data['Bullish_Engulfing'] = bullish_engulfing
        self.data['Bearish_Engulfing'] = bearish_engulfing
    
    def identify_harami(self):
        """Identify Bullish and Bearish Harami patterns"""
        bullish_harami = []
        bearish_harami = []
        
        for i in range(len(self.data)):
            if i == 0:
                bullish_harami.append(False)
                bearish_harami.append(False)
                continue
            
            current = self.data.iloc[i]
            previous = self.data.iloc[i-1]
            
            # Check if current candle is inside previous candle's body
            inside_body = (min(current['Open'], current['Close']) > min(previous['Open'], previous['Close']) and
                          max(current['Open'], current['Close']) < max(previous['Open'], previous['Close']))
            
            # Bullish Harami
            if self.is_bearish(i-1) and self.is_bullish(i) and inside_body:
                bullish_harami.append(True)
            else:
                bullish_harami.append(False)
            
            # Bearish Harami
            if self.is_bullish(i-1) and self.is_bearish(i) and inside_body:
                bearish_harami.append(True)
            else:
                bearish_harami.append(False)
        
        self.data['Bullish_Harami'] = bullish_harami
        self.data['Bearish_Harami'] = bearish_harami
    
    def identify_shooting_star(self):
        """Identify Shooting Star patterns"""
        shooting_star = []
        
        for i in range(len(self.data)):
            body = self.body_size(i)
            upper_shadow = self.upper_shadow(i)
            lower_shadow = self.lower_shadow(i)
            
            # Shooting Star: small body, long upper shadow, small lower shadow
            if (upper_shadow >= 2 * body and 
                lower_shadow <= 0.5 * body and 
                body > 0):
                shooting_star.append(True)
            else:
                shooting_star.append(False)
        
        self.data['Shooting_Star'] = shooting_star
    
    def identify_morning_star(self):
        """Identify Morning Star patterns (3-candle pattern)"""
        morning_star = []
        
        for i in range(len(self.data)):
            if i < 2:
                morning_star.append(False)
                continue
            
            first = self.data.iloc[i-2]
            second = self.data.iloc[i-1]
            third = self.data.iloc[i]
            
            # Morning Star: bearish, small body, bullish
            if (self.is_bearish(i-2) and 
                self.body_size(i-1) < 0.5 * self.body_size(i-2) and
                self.is_bullish(i) and
                third['Close'] > (first['Open'] + first['Close']) / 2):
                morning_star.append(True)
            else:
                morning_star.append(False)
        
        self.data['Morning_Star'] = morning_star
    
    def identify_evening_star(self):
        """Identify Evening Star patterns (3-candle pattern)"""
        evening_star = []
        
        for i in range(len(self.data)):
            if i < 2:
                evening_star.append(False)
                continue
            
            first = self.data.iloc[i-2]
            second = self.data.iloc[i-1]
            third = self.data.iloc[i]
            
            # Evening Star: bullish, small body, bearish
            if (self.is_bullish(i-2) and 
                self.body_size(i-1) < 0.5 * self.body_size(i-2) and
                self.is_bearish(i) and
                third['Close'] < (first['Open'] + first['Close']) / 2):
                evening_star.append(True)
            else:
                evening_star.append(False)
        
        self.data['Evening_Star'] = evening_star
    
    def identify_three_white_soldiers(self):
        """Identify Three White Soldiers pattern"""
        three_white_soldiers = []
        
        for i in range(len(self.data)):
            if i < 2:
                three_white_soldiers.append(False)
                continue
            
            # Three consecutive bullish candles with higher closes
            if (self.is_bullish(i-2) and self.is_bullish(i-1) and self.is_bullish(i) and
                self.data.iloc[i-1]['Close'] > self.data.iloc[i-2]['Close'] and
                self.data.iloc[i]['Close'] > self.data.iloc[i-1]['Close']):
                three_white_soldiers.append(True)
            else:
                three_white_soldiers.append(False)
        
        self.data['Three_White_Soldiers'] = three_white_soldiers
    
    def identify_three_black_crows(self):
        """Identify Three Black Crows pattern"""
        three_black_crows = []
        
        for i in range(len(self.data)):
            if i < 2:
                three_black_crows.append(False)
                continue
            
            # Three consecutive bearish candles with lower closes
            if (self.is_bearish(i-2) and self.is_bearish(i-1) and self.is_bearish(i) and
                self.data.iloc[i-1]['Close'] < self.data.iloc[i-2]['Close'] and
                self.data.iloc[i]['Close'] < self.data.iloc[i-1]['Close']):
                three_black_crows.append(True)
            else:
                three_black_crows.append(False)
        
        self.data['Three_Black_Crows'] = three_black_crows
    
    def identify_spinning_top(self):
        """Identify Spinning Top patterns"""
        spinning_top = []
        
        for i in range(len(self.data)):
            body = self.body_size(i)
            upper_shadow = self.upper_shadow(i)
            lower_shadow = self.lower_shadow(i)
            total_range = self.data.iloc[i]['High'] - self.data.iloc[i]['Low']
            
            # Spinning Top: small body with relatively long shadows on both sides
            if (body <= 0.3 * total_range and
                upper_shadow >= 0.3 * total_range and
                lower_shadow >= 0.3 * total_range and
                total_range > 0):
                spinning_top.append(True)
            else:
                spinning_top.append(False)
        
        self.data['Spinning_Top'] = spinning_top
    
    def identify_marubozu(self):
        """Identify Marubozu patterns (white and black)"""
        white_marubozu = []
        black_marubozu = []
        
        for i in range(len(self.data)):
            body = self.body_size(i)
            upper_shadow = self.upper_shadow(i)
            lower_shadow = self.lower_shadow(i)
            total_range = self.data.iloc[i]['High'] - self.data.iloc[i]['Low']
            
            # Marubozu: very small or no shadows
            if (upper_shadow <= 0.1 * body and lower_shadow <= 0.1 * body and body > 0):
                if self.is_bullish(i):
                    white_marubozu.append(True)
                    black_marubozu.append(False)
                else:
                    white_marubozu.append(False)
                    black_marubozu.append(True)
            else:
                white_marubozu.append(False)
                black_marubozu.append(False)
        
        self.data['White_Marubozu'] = white_marubozu
        self.data['Black_Marubozu'] = black_marubozu
    
    def get_recent_patterns(self, periods: int = 10) -> Dict[str, List[int]]:
        """Get patterns identified in recent periods"""
        pattern_columns = [col for col in self.data.columns if col not in ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
        recent_patterns = {}
        
        for pattern in pattern_columns:
            pattern_indices = []
            recent_data = self.data.tail(periods)
            
            for i, (idx, row) in enumerate(recent_data.iterrows()):
                if row[pattern]:
                    pattern_indices.append(len(self.data) - periods + i)
            
            if pattern_indices:
                recent_patterns[pattern] = pattern_indices
        
        return recent_patterns
    
    def get_pattern_signals(self) -> Dict[str, str]:
        """Get bullish/bearish signals from recent patterns"""
        recent_patterns = self.get_recent_patterns(5)  # Last 5 periods
        
        bullish_patterns = [
            'Hammer', 'Bullish_Engulfing', 'Bullish_Harami', 
            'Morning_Star', 'Three_White_Soldiers', 'White_Marubozu'
        ]
        
        bearish_patterns = [
            'Hanging_Man', 'Bearish_Engulfing', 'Bearish_Harami',
            'Shooting_Star', 'Evening_Star', 'Three_Black_Crows', 'Black_Marubozu'
        ]
        
        signals = {'overall': 'Neutral', 'patterns_found': []}
        
        bullish_count = 0
        bearish_count = 0
        
        for pattern, indices in recent_patterns.items():
            if pattern in bullish_patterns:
                bullish_count += len(indices)
                signals['patterns_found'].append(f"{pattern} (Bullish)")
            elif pattern in bearish_patterns:
                bearish_count += len(indices)
                signals['patterns_found'].append(f"{pattern} (Bearish)")
            else:
                signals['patterns_found'].append(f"{pattern} (Neutral)")
        
        if bullish_count > bearish_count:
            signals['overall'] = 'Bullish'
        elif bearish_count > bullish_count:
            signals['overall'] = 'Bearish'
        
        return signals
    
    def get_data_with_patterns(self) -> pd.DataFrame:
        """Return data with all identified patterns"""
        return self.data
