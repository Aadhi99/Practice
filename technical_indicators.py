import pandas as pd
import numpy as np
from typing import Dict, Tuple
import config

# Try to import ta library, fall back to manual calculations if not available
try:
    import ta
    TA_AVAILABLE = True
except ImportError:
    ta = None
    TA_AVAILABLE = False
    print("Warning: ta library not available. Using manual technical indicator calculations.")

class TechnicalIndicators:
    """Class to calculate various technical indicators"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        required = {'Open','High','Low','Close','Volume'}
        if not required.issubset(self.data.columns) or self.data.empty:
            return
        self.calculate_all_indicators()
    
    def calculate_all_indicators(self):
        """Calculate all technical indicators"""
        self.calculate_moving_averages()
        self.calculate_rsi()
        self.calculate_macd()
        self.calculate_bollinger_bands()
        self.calculate_stochastic()
        self.calculate_williams_r()
        self.calculate_atr()
        self.calculate_obv()
        self.calculate_cci()
        self.calculate_adx()
    
    def calculate_moving_averages(self):
        """Calculate Simple and Exponential Moving Averages"""
        if not TA_AVAILABLE:
            # Manual SMA / EMA fallbacks
            self.data[f'SMA_{config.SMA_SHORT}'] = self.data['Close'].rolling(config.SMA_SHORT).mean()
            self.data[f'SMA_{config.SMA_LONG}'] = self.data['Close'].rolling(config.SMA_LONG).mean()
            self.data[f'EMA_{config.EMA_SHORT}'] = self.data['Close'].ewm(span=config.EMA_SHORT).mean()
            self.data[f'EMA_{config.EMA_LONG}'] = self.data['Close'].ewm(span=config.EMA_LONG).mean()
            self.data['SMA_200'] = self.data['Close'].rolling(200).mean()
            self.data['EMA_9'] = self.data['Close'].ewm(span=9).mean()
            return
        self.data[f'SMA_{config.SMA_SHORT}'] = ta.trend.sma_indicator(
            self.data['Close'], window=config.SMA_SHORT
        )
        self.data[f'SMA_{config.SMA_LONG}'] = ta.trend.sma_indicator(
            self.data['Close'], window=config.SMA_LONG
        )
        
        # Exponential Moving Averages
        self.data[f'EMA_{config.EMA_SHORT}'] = ta.trend.ema_indicator(
            self.data['Close'], window=config.EMA_SHORT
        )
        self.data[f'EMA_{config.EMA_LONG}'] = ta.trend.ema_indicator(
            self.data['Close'], window=config.EMA_LONG
        )
        
        # Additional moving averages
        self.data['SMA_200'] = ta.trend.sma_indicator(self.data['Close'], window=200)
        self.data['EMA_9'] = ta.trend.ema_indicator(self.data['Close'], window=9)
    
    def calculate_rsi(self):
        """Calculate Relative Strength Index"""
        if not TA_AVAILABLE:
            delta = self.data['Close'].diff()
            gain = delta.clip(lower=0)
            loss = -delta.clip(upper=0)
            roll_gain = gain.rolling(window=config.RSI_PERIOD).mean()
            roll_loss = loss.rolling(window=config.RSI_PERIOD).mean()
            rs = roll_gain / roll_loss.replace(0, np.nan)
            self.data['RSI'] = 100 - (100 / (1 + rs))
            return
        self.data['RSI'] = ta.momentum.rsi(self.data['Close'], window=config.RSI_PERIOD)
    
    def calculate_macd(self):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        if not TA_AVAILABLE:
            ema_fast = self.data['Close'].ewm(span=config.MACD_FAST).mean()
            ema_slow = self.data['Close'].ewm(span=config.MACD_SLOW).mean()
            macd = ema_fast - ema_slow
            signal = macd.ewm(span=config.MACD_SIGNAL).mean()
            self.data['MACD'] = macd
            self.data['MACD_Signal'] = signal
            self.data['MACD_Histogram'] = macd - signal
            return
        macd = ta.trend.MACD(
            self.data['Close'],
            window_fast=config.MACD_FAST,
            window_slow=config.MACD_SLOW,
            window_sign=config.MACD_SIGNAL
        )
        
        self.data['MACD'] = macd.macd()
        self.data['MACD_Signal'] = macd.macd_signal()
        self.data['MACD_Histogram'] = macd.macd_diff()
    
    def calculate_bollinger_bands(self):
        """Calculate Bollinger Bands"""
        if not TA_AVAILABLE:
            ma = self.data['Close'].rolling(config.BOLLINGER_PERIOD).mean()
            std = self.data['Close'].rolling(config.BOLLINGER_PERIOD).std()
            self.data['BB_Upper'] = ma + config.BOLLINGER_STD * std
            self.data['BB_Middle'] = ma
            self.data['BB_Lower'] = ma - config.BOLLINGER_STD * std
            self.data['BB_Width'] = (self.data['BB_Upper'] - self.data['BB_Lower']) / self.data['BB_Middle']
            self.data['BB_Position'] = (self.data['Close'] - self.data['BB_Lower']) / (self.data['BB_Upper'] - self.data['BB_Lower'])
            return
        bollinger = ta.volatility.BollingerBands(
            self.data['Close'],
            window=config.BOLLINGER_PERIOD,
            window_dev=config.BOLLINGER_STD
        )
        
        self.data['BB_Upper'] = bollinger.bollinger_hband()
        self.data['BB_Middle'] = bollinger.bollinger_mavg()
        self.data['BB_Lower'] = bollinger.bollinger_lband()
        self.data['BB_Width'] = (self.data['BB_Upper'] - self.data['BB_Lower']) / self.data['BB_Middle']
        self.data['BB_Position'] = (self.data['Close'] - self.data['BB_Lower']) / (self.data['BB_Upper'] - self.data['BB_Lower'])
    
    def calculate_stochastic(self):
        """Calculate Stochastic Oscillator"""
        if not TA_AVAILABLE:
            low_min = self.data['Low'].rolling(14).min()
            high_max = self.data['High'].rolling(14).max()
            k = (self.data['Close'] - low_min) / (high_max - low_min).replace(0, np.nan) * 100
            self.data['Stoch_K'] = k.rolling(3).mean()
            self.data['Stoch_D'] = self.data['Stoch_K'].rolling(3).mean()
            return
        stoch = ta.momentum.StochasticOscillator(
            self.data['High'], self.data['Low'], self.data['Close']
        )
        
        self.data['Stoch_K'] = stoch.stoch()
        self.data['Stoch_D'] = stoch.stoch_signal()
    
    def calculate_williams_r(self):
        """Calculate Williams %R"""
        if not TA_AVAILABLE:
            high_max = self.data['High'].rolling(14).max()
            low_min = self.data['Low'].rolling(14).min()
            self.data['Williams_R'] = (high_max - self.data['Close']) / (high_max - low_min).replace(0, np.nan) * -100
            return
        self.data['Williams_R'] = ta.momentum.williams_r(
            self.data['High'], self.data['Low'], self.data['Close']
        )
    
    def calculate_atr(self):
        """Calculate Average True Range"""
        if not TA_AVAILABLE:
            high_low = self.data['High'] - self.data['Low']
            high_close = (self.data['High'] - self.data['Close'].shift()).abs()
            low_close = (self.data['Low'] - self.data['Close'].shift()).abs()
            tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
            self.data['ATR'] = tr.rolling(14).mean()
            return
        self.data['ATR'] = ta.volatility.average_true_range(
            self.data['High'], self.data['Low'], self.data['Close']
        )
    
    def calculate_obv(self):
        """Calculate On-Balance Volume"""
        if not TA_AVAILABLE:
            obv = [0]
            for i in range(1, len(self.data)):
                if self.data['Close'].iloc[i] > self.data['Close'].iloc[i-1]:
                    obv.append(obv[-1] + self.data['Volume'].iloc[i])
                elif self.data['Close'].iloc[i] < self.data['Close'].iloc[i-1]:
                    obv.append(obv[-1] - self.data['Volume'].iloc[i])
                else:
                    obv.append(obv[-1])
            self.data['OBV'] = obv
            return
        self.data['OBV'] = ta.volume.on_balance_volume(
            self.data['Close'], self.data['Volume']
        )
    
    def calculate_cci(self):
        """Calculate Commodity Channel Index"""
        if not TA_AVAILABLE:
            tp = (self.data['High'] + self.data['Low'] + self.data['Close']) / 3
            sma_tp = tp.rolling(20).mean()
            mad = (tp - sma_tp).abs().rolling(20).mean()
            self.data['CCI'] = (tp - sma_tp) / (0.015 * mad)
            return
        self.data['CCI'] = ta.trend.cci(
            self.data['High'], self.data['Low'], self.data['Close']
        )
    
    def calculate_adx(self):
        """Calculate Average Directional Index"""
        if not TA_AVAILABLE:
            # Simple ADX approximation (rough)
            high_diff = self.data['High'].diff()
            low_diff = self.data['Low'].diff()
            plus_dm = ((high_diff > low_diff) & (high_diff > 0)).astype(int) * high_diff.clip(lower=0)
            minus_dm = ((low_diff > high_diff) & (low_diff > 0)).astype(int) * (-low_diff.clip(upper=0))
            tr_components = [
                (self.data['High'] - self.data['Low']),
                (self.data['High'] - self.data['Close'].shift()).abs(),
                (self.data['Low'] - self.data['Close'].shift()).abs()
            ]
            tr = pd.concat(tr_components, axis=1).max(axis=1)
            atr = tr.rolling(14).mean()
            plus_di = 100 * (plus_dm.rolling(14).mean() / atr)
            minus_di = 100 * (minus_dm.rolling(14).mean() / atr)
            dx = ( (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0,np.nan) ) * 100
            self.data['ADX'] = dx.rolling(14).mean()
            self.data['DI_Plus'] = plus_di
            self.data['DI_Minus'] = minus_di
            return
        self.data['ADX'] = ta.trend.adx(
            self.data['High'], self.data['Low'], self.data['Close']
        )
        self.data['DI_Plus'] = ta.trend.adx_pos(
            self.data['High'], self.data['Low'], self.data['Close']
        )
        self.data['DI_Minus'] = ta.trend.adx_neg(
            self.data['High'], self.data['Low'], self.data['Close']
        )
    
    def get_trend_signals(self) -> Dict[str, str]:
        """Analyze trend signals from various indicators"""
        signals = {}
        if self.data.empty:
            return signals
        latest = self.data.iloc[-1]
        
        # Moving Average Signals
        if f'SMA_{config.SMA_SHORT}' in self.data.columns and f'SMA_{config.SMA_LONG}' in self.data.columns:
            if latest['Close'] > latest[f'SMA_{config.SMA_SHORT}'] > latest[f'SMA_{config.SMA_LONG}']:
                signals['MA_Trend'] = 'Bullish'
            elif latest['Close'] < latest[f'SMA_{config.SMA_SHORT}'] < latest[f'SMA_{config.SMA_LONG}']:
                signals['MA_Trend'] = 'Bearish'
            else:
                signals['MA_Trend'] = 'Neutral'
        if 'RSI' in latest:
            rsi = latest['RSI']
            if rsi > 70:
                signals['RSI'] = 'Overbought'
            elif rsi < 30:
                signals['RSI'] = 'Oversold'
            else:
                signals['RSI'] = 'Neutral'
        if 'MACD' in latest and 'MACD_Signal' in latest:
            signals['MACD'] = 'Bullish' if latest['MACD'] > latest['MACD_Signal'] else 'Bearish'
        if 'BB_Position' in latest:
            bb_pos = latest['BB_Position']
            if bb_pos > 0.8:
                signals['Bollinger'] = 'Overbought'
            elif bb_pos < 0.2:
                signals['Bollinger'] = 'Oversold'
            else:
                signals['Bollinger'] = 'Neutral'
        if 'Stoch_K' in latest:
            if latest['Stoch_K'] > 80:
                signals['Stochastic'] = 'Overbought'
            elif latest['Stoch_K'] < 20:
                signals['Stochastic'] = 'Oversold'
            else:
                signals['Stochastic'] = 'Neutral'
        return signals
    
    def get_momentum_score(self) -> float:
        """Calculate overall momentum score (0-100)"""
        if self.data.empty:
            return 0.0
        latest = self.data.iloc[-1]
        score = 0
        if 'RSI' in latest:
            rsi = latest['RSI']
            if rsi > 50:
                score += (rsi - 50) / 2
        if 'MACD' in latest and 'MACD_Signal' in latest and latest['MACD'] > latest['MACD_Signal']:
            score += 25
        if f'SMA_{config.SMA_SHORT}' in latest and latest['Close'] > latest[f'SMA_{config.SMA_SHORT}']:
            score += 12.5
        if f'SMA_{config.SMA_SHORT}' in latest and f'SMA_{config.SMA_LONG}' in latest and latest[f'SMA_{config.SMA_SHORT}'] > latest[f'SMA_{config.SMA_LONG}']:
            score += 12.5
        if 'BB_Position' in latest:
            bb_pos = latest['BB_Position']
            if 0.2 <= bb_pos <= 0.8:
                score += 25 * (1 - abs(bb_pos - 0.5) * 2)
        return float(min(max(score, 0), 100))
    
    def get_volatility_metrics(self) -> Dict[str, float]:
        """Calculate volatility metrics"""
        if self.data.empty:
            return {}
        latest = self.data.iloc[-1]
        return {
            'atr': latest.get('ATR', np.nan),
            'bb_width': latest.get('BB_Width', np.nan),
            'price_volatility': self.data['Close'].pct_change().std() * 100,
            'volume_volatility': self.data['Volume'].pct_change().std() * 100
        }
    
    def get_support_resistance_levels(self) -> Dict[str, float]:
        """Calculate support and resistance levels"""
        if self.data.empty:
            return {}
        recent_data = self.data.tail(50)
        if recent_data.empty:
            return {}
        resistance = recent_data['High'].max()
        support = recent_data['Low'].min()
        high = recent_data['High'].iloc[-1]
        low = recent_data['Low'].iloc[-1]
        close = recent_data['Close'].iloc[-1]
        pivot = (high + low + close) / 3
        r1 = 2 * pivot - low
        s1 = 2 * pivot - high
        r2 = pivot + (high - low)
        s2 = pivot - (high - low)
        return {
            'resistance': resistance,
            'support': support,
            'pivot_point': pivot,
            'resistance_1': r1,
            'support_1': s1,
            'resistance_2': r2,
            'support_2': s2
        }
    
    def get_data_with_indicators(self) -> pd.DataFrame:
        """Return data with all calculated indicators"""
        return self.data
