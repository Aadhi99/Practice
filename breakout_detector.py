import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from datetime import datetime, timedelta

class BreakoutDetector:
    """Class to detect various types of breakouts and breakdowns"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.breakouts = {}
        
    def detect_all_breakouts(self) -> Dict[str, Any]:
        """Detect all types of breakouts and return comprehensive analysis"""
        
        breakout_analysis = {
            'resistance_breakouts': self.detect_resistance_breakout(),
            'support_breakdowns': self.detect_support_breakdown(),
            'bollinger_breakouts': self.detect_bollinger_band_breakout(),
            'volume_breakouts': self.detect_volume_breakout(),
            'consolidation_breakouts': self.detect_consolidation_breakout(),
            'pattern_breakouts': self.detect_pattern_breakouts(),
            'momentum_breakouts': self.detect_momentum_breakout(),
            'gap_breakouts': self.detect_gap_breakout(),
            'overall_breakout_score': 0,
            'breakout_direction': 'Neutral',
            'breakout_strength': 'None',
            'breakout_probability': 0.0
        }
        
        # Calculate overall breakout score
        breakout_analysis['overall_breakout_score'] = self._calculate_overall_score(breakout_analysis)
        breakout_analysis['breakout_direction'] = self._determine_direction(breakout_analysis)
        breakout_analysis['breakout_strength'] = self._determine_strength(breakout_analysis['overall_breakout_score'])
        breakout_analysis['breakout_probability'] = self._calculate_probability(breakout_analysis)
        
        return breakout_analysis
    
    def detect_resistance_breakout(self) -> Dict[str, Any]:
        """Detect breakout above resistance levels"""
        if len(self.data) < 50:
            return {'detected': False, 'reason': 'Insufficient data'}
        
        # Calculate resistance levels using rolling highs
        window = 20
        self.data['Resistance_20'] = self.data['High'].rolling(window=window).max()
        self.data['Resistance_50'] = self.data['High'].rolling(window=50).max()
        
        current_price = self.data['Close'].iloc[-1]
        previous_resistance_20 = self.data['Resistance_20'].iloc[-2]
        previous_resistance_50 = self.data['Resistance_50'].iloc[-2]
        
        # Check for breakout conditions
        volume_confirmation = self._check_volume_confirmation()
        
        breakout_20 = current_price > previous_resistance_20 * 1.001  # 0.1% buffer
        breakout_50 = current_price > previous_resistance_50 * 1.001
        
        # Calculate resistance touch count
        resistance_touches = self._count_resistance_touches(previous_resistance_20, window=window)
        
        return {
            'detected': breakout_20 or breakout_50,
            'resistance_20_breakout': breakout_20,
            'resistance_50_breakout': breakout_50,
            'current_price': current_price,
            'resistance_20_level': previous_resistance_20,
            'resistance_50_level': previous_resistance_50,
            'volume_confirmation': volume_confirmation,
            'resistance_touches': resistance_touches,
            'breakout_strength': 'Strong' if (breakout_20 and volume_confirmation and resistance_touches >= 3) else 'Weak',
            'score': self._score_resistance_breakout(breakout_20, breakout_50, volume_confirmation, resistance_touches)
        }
    
    def detect_support_breakdown(self) -> Dict[str, Any]:
        """Detect breakdown below support levels"""
        if len(self.data) < 50:
            return {'detected': False, 'reason': 'Insufficient data'}
        
        # Calculate support levels using rolling lows
        window = 20
        self.data['Support_20'] = self.data['Low'].rolling(window=window).min()
        self.data['Support_50'] = self.data['Low'].rolling(window=50).min()
        
        current_price = self.data['Close'].iloc[-1]
        previous_support_20 = self.data['Support_20'].iloc[-2]
        previous_support_50 = self.data['Support_50'].iloc[-2]
        
        # Check for breakdown conditions
        volume_confirmation = self._check_volume_confirmation()
        
        breakdown_20 = current_price < previous_support_20 * 0.999  # 0.1% buffer
        breakdown_50 = current_price < previous_support_50 * 0.999
        
        # Calculate support touch count
        support_touches = self._count_support_touches(previous_support_20, window=window)
        
        return {
            'detected': breakdown_20 or breakdown_50,
            'support_20_breakdown': breakdown_20,
            'support_50_breakdown': breakdown_50,
            'current_price': current_price,
            'support_20_level': previous_support_20,
            'support_50_level': previous_support_50,
            'volume_confirmation': volume_confirmation,
            'support_touches': support_touches,
            'breakdown_strength': 'Strong' if (breakdown_20 and volume_confirmation and support_touches >= 3) else 'Weak',
            'score': self._score_support_breakdown(breakdown_20, breakdown_50, volume_confirmation, support_touches)
        }
    
    def detect_bollinger_band_breakout(self) -> Dict[str, Any]:
        """Detect Bollinger Band breakouts"""
        if 'BB_Upper' not in self.data.columns or 'BB_Lower' not in self.data.columns:
            return {'detected': False, 'reason': 'Bollinger Bands not calculated'}
        
        current_price = self.data['Close'].iloc[-1]
        bb_upper = self.data['BB_Upper'].iloc[-1]
        bb_lower = self.data['BB_Lower'].iloc[-1]
        bb_middle = self.data['BB_Middle'].iloc[-1]
        
        # Check for breakouts
        upper_breakout = current_price > bb_upper
        lower_breakdown = current_price < bb_lower
        
        # Calculate BB squeeze (low volatility before breakout)
        bb_width = self.data['BB_Width'].rolling(20).mean().iloc[-1]
        bb_squeeze = bb_width < self.data['BB_Width'].rolling(50).quantile(0.2).iloc[-1]
        
        volume_confirmation = self._check_volume_confirmation()
        
        return {
            'detected': upper_breakout or lower_breakdown,
            'upper_breakout': upper_breakout,
            'lower_breakdown': lower_breakdown,
            'current_price': current_price,
            'bb_upper': bb_upper,
            'bb_lower': bb_lower,
            'bb_middle': bb_middle,
            'bb_squeeze': bb_squeeze,
            'volume_confirmation': volume_confirmation,
            'direction': 'Bullish' if upper_breakout else 'Bearish' if lower_breakdown else 'Neutral',
            'score': self._score_bollinger_breakout(upper_breakout, lower_breakdown, bb_squeeze, volume_confirmation)
        }
    
    def detect_volume_breakout(self) -> Dict[str, Any]:
        """Detect volume breakouts indicating strong interest"""
        if len(self.data) < 20:
            return {'detected': False, 'reason': 'Insufficient data'}
        
        current_volume = self.data['Volume'].iloc[-1]
        avg_volume_20 = self.data['Volume'].rolling(20).mean().iloc[-2]
        avg_volume_50 = self.data['Volume'].rolling(50).mean().iloc[-2]
        
        # Volume breakout thresholds
        volume_spike_2x = current_volume > avg_volume_20 * 2.0
        volume_spike_1_5x = current_volume > avg_volume_20 * 1.5
        volume_above_50day = current_volume > avg_volume_50 * 1.2
        
        # Price movement with volume
        price_change = self.data['Close'].pct_change().iloc[-1]
        
        return {
            'detected': volume_spike_1_5x,
            'volume_spike_2x': volume_spike_2x,
            'volume_spike_1_5x': volume_spike_1_5x,
            'volume_above_50day': volume_above_50day,
            'current_volume': current_volume,
            'avg_volume_20': avg_volume_20,
            'avg_volume_50': avg_volume_50,
            'volume_ratio': current_volume / avg_volume_20,
            'price_change': price_change,
            'price_volume_sync': (price_change > 0.02 and volume_spike_1_5x) or (price_change < -0.02 and volume_spike_1_5x),
            'score': self._score_volume_breakout(volume_spike_2x, volume_spike_1_5x, price_change)
        }
    
    def detect_consolidation_breakout(self) -> Dict[str, Any]:
        """Detect breakout from consolidation patterns"""
        if len(self.data) < 30:
            return {'detected': False, 'reason': 'Insufficient data'}
        
        # Analyze recent price action for consolidation
        recent_data = self.data.tail(20)
        
        # Calculate consolidation metrics
        price_range = recent_data['High'].max() - recent_data['Low'].min()
        avg_price = recent_data['Close'].mean()
        consolidation_ratio = price_range / avg_price
        
        # Volume during consolidation
        avg_volume_consolidation = recent_data['Volume'].mean()
        avg_volume_before = self.data.tail(40).head(20)['Volume'].mean()
        
        # Check for tight consolidation
        tight_consolidation = consolidation_ratio < 0.05  # 5% range
        decreasing_volume = avg_volume_consolidation < avg_volume_before * 0.8
        
        # Check for breakout
        current_price = self.data['Close'].iloc[-1]
        consolidation_high = recent_data['High'].max()
        consolidation_low = recent_data['Low'].min()
        
        upside_breakout = current_price > consolidation_high * 1.002
        downside_breakdown = current_price < consolidation_low * 0.998
        
        volume_confirmation = self._check_volume_confirmation()
        
        return {
            'detected': (tight_consolidation or decreasing_volume) and (upside_breakout or downside_breakdown),
            'tight_consolidation': tight_consolidation,
            'decreasing_volume': decreasing_volume,
            'upside_breakout': upside_breakout,
            'downside_breakdown': downside_breakdown,
            'consolidation_ratio': consolidation_ratio,
            'consolidation_high': consolidation_high,
            'consolidation_low': consolidation_low,
            'current_price': current_price,
            'volume_confirmation': volume_confirmation,
            'direction': 'Bullish' if upside_breakout else 'Bearish' if downside_breakdown else 'Neutral',
            'score': self._score_consolidation_breakout(tight_consolidation, upside_breakout, downside_breakdown, volume_confirmation)
        }
    
    def detect_pattern_breakouts(self) -> Dict[str, Any]:
        """Detect breakouts from chart patterns (triangles, flags, etc.)"""
        if len(self.data) < 50:
            return {'detected': False, 'reason': 'Insufficient data'}
        
        # Detect triangle patterns
        triangle_breakout = self._detect_triangle_breakout()
        
        # Detect flag patterns
        flag_breakout = self._detect_flag_breakout()
        
        # Detect wedge patterns
        wedge_breakout = self._detect_wedge_breakout()
        
        any_pattern_breakout = (triangle_breakout['detected'] or 
                               flag_breakout['detected'] or 
                               wedge_breakout['detected'])
        
        return {
            'detected': any_pattern_breakout,
            'triangle_breakout': triangle_breakout,
            'flag_breakout': flag_breakout,
            'wedge_breakout': wedge_breakout,
            'score': max(triangle_breakout.get('score', 0), 
                        flag_breakout.get('score', 0), 
                        wedge_breakout.get('score', 0))
        }
    
    def detect_momentum_breakout(self) -> Dict[str, Any]:
        """Detect momentum-based breakouts"""
        if 'RSI' not in self.data.columns or 'MACD' not in self.data.columns:
            return {'detected': False, 'reason': 'Technical indicators not calculated'}
        
        current_rsi = self.data['RSI'].iloc[-1]
        current_macd = self.data['MACD'].iloc[-1]
        current_macd_signal = self.data['MACD_Signal'].iloc[-1]
        
        # RSI breakout conditions
        rsi_bullish_breakout = current_rsi > 60 and self.data['RSI'].iloc[-2] <= 60
        rsi_bearish_breakdown = current_rsi < 40 and self.data['RSI'].iloc[-2] >= 40
        
        # MACD breakout conditions
        macd_bullish_cross = current_macd > current_macd_signal and self.data['MACD'].iloc[-2] <= self.data['MACD_Signal'].iloc[-2]
        macd_bearish_cross = current_macd < current_macd_signal and self.data['MACD'].iloc[-2] >= self.data['MACD_Signal'].iloc[-2]
        
        # Price momentum
        price_momentum = self.data['Close'].pct_change(5).iloc[-1]  # 5-day momentum
        
        return {
            'detected': rsi_bullish_breakout or rsi_bearish_breakdown or macd_bullish_cross or macd_bearish_cross,
            'rsi_bullish_breakout': rsi_bullish_breakout,
            'rsi_bearish_breakdown': rsi_bearish_breakdown,
            'macd_bullish_cross': macd_bullish_cross,
            'macd_bearish_cross': macd_bearish_cross,
            'current_rsi': current_rsi,
            'current_macd': current_macd,
            'price_momentum': price_momentum,
            'direction': self._determine_momentum_direction(rsi_bullish_breakout, rsi_bearish_breakdown, 
                                                          macd_bullish_cross, macd_bearish_cross),
            'score': self._score_momentum_breakout(rsi_bullish_breakout, rsi_bearish_breakdown, 
                                                  macd_bullish_cross, macd_bearish_cross, price_momentum)
        }
    
    def detect_gap_breakout(self) -> Dict[str, Any]:
        """Detect gap breakouts"""
        if len(self.data) < 5:
            return {'detected': False, 'reason': 'Insufficient data'}
        
        current_open = self.data['Open'].iloc[-1]
        previous_close = self.data['Close'].iloc[-2]
        current_high = self.data['High'].iloc[-1]
        current_low = self.data['Low'].iloc[-1]
        
        # Calculate gap
        gap_up = current_open > previous_close * 1.005  # 0.5% gap up
        gap_down = current_open < previous_close * 0.995  # 0.5% gap down
        
        gap_size = abs(current_open - previous_close) / previous_close
        
        # Check if gap is filled
        gap_filled = False
        if gap_up:
            gap_filled = current_low <= previous_close
        elif gap_down:
            gap_filled = current_high >= previous_close
        
        volume_confirmation = self._check_volume_confirmation()
        
        return {
            'detected': gap_up or gap_down,
            'gap_up': gap_up,
            'gap_down': gap_down,
            'gap_size': gap_size,
            'gap_filled': gap_filled,
            'current_open': current_open,
            'previous_close': previous_close,
            'volume_confirmation': volume_confirmation,
            'direction': 'Bullish' if gap_up else 'Bearish' if gap_down else 'Neutral',
            'score': self._score_gap_breakout(gap_up, gap_down, gap_size, gap_filled, volume_confirmation)
        }
    
    def _check_volume_confirmation(self) -> bool:
        """Check if current volume confirms the breakout"""
        if len(self.data) < 20:
            return False
        
        current_volume = self.data['Volume'].iloc[-1]
        avg_volume = self.data['Volume'].rolling(20).mean().iloc[-2]
        
        return current_volume > avg_volume * 1.2  # 20% above average
    
    def _count_resistance_touches(self, resistance_level: float, window: int = 20) -> int:
        """Count how many times price touched resistance level"""
        recent_data = self.data.tail(window)
        touches = 0
        
        for _, row in recent_data.iterrows():
            if abs(row['High'] - resistance_level) / resistance_level < 0.01:  # Within 1%
                touches += 1
        
        return touches
    
    def _count_support_touches(self, support_level: float, window: int = 20) -> int:
        """Count how many times price touched support level"""
        recent_data = self.data.tail(window)
        touches = 0
        
        for _, row in recent_data.iterrows():
            if abs(row['Low'] - support_level) / support_level < 0.01:  # Within 1%
                touches += 1
        
        return touches
    
    def _detect_triangle_breakout(self) -> Dict[str, Any]:
        """Detect triangle pattern breakout"""
        # Simplified triangle detection
        recent_highs = self.data['High'].tail(20)
        recent_lows = self.data['Low'].tail(20)
        
        # Check for converging highs and lows
        high_trend = np.polyfit(range(len(recent_highs)), recent_highs, 1)[0]
        low_trend = np.polyfit(range(len(recent_lows)), recent_lows, 1)[0]
        
        # Triangle if highs declining and lows rising (or vice versa)
        triangle_detected = (high_trend < 0 and low_trend > 0) or (high_trend > 0 and low_trend < 0)
        
        current_price = self.data['Close'].iloc[-1]
        triangle_high = recent_highs.max()
        triangle_low = recent_lows.min()
        
        breakout = current_price > triangle_high or current_price < triangle_low
        
        return {
            'detected': triangle_detected and breakout,
            'triangle_pattern': triangle_detected,
            'breakout': breakout,
            'direction': 'Bullish' if current_price > triangle_high else 'Bearish' if current_price < triangle_low else 'Neutral',
            'score': 70 if (triangle_detected and breakout) else 0
        }
    
    def _detect_flag_breakout(self) -> Dict[str, Any]:
        """Detect flag pattern breakout"""
        # Simplified flag detection
        # Look for strong move followed by consolidation
        
        if len(self.data) < 30:
            return {'detected': False, 'score': 0}
        
        # Check for initial strong move (flag pole)
        pole_data = self.data.tail(30).head(10)
        consolidation_data = self.data.tail(20).head(15)
        
        pole_move = abs(pole_data['Close'].iloc[-1] - pole_data['Close'].iloc[0]) / pole_data['Close'].iloc[0]
        consolidation_range = (consolidation_data['High'].max() - consolidation_data['Low'].min()) / consolidation_data['Close'].mean()
        
        flag_pattern = pole_move > 0.05 and consolidation_range < 0.03  # 5% move, 3% consolidation
        
        current_price = self.data['Close'].iloc[-1]
        flag_high = consolidation_data['High'].max()
        flag_low = consolidation_data['Low'].min()
        
        breakout = current_price > flag_high or current_price < flag_low
        
        return {
            'detected': flag_pattern and breakout,
            'flag_pattern': flag_pattern,
            'breakout': breakout,
            'pole_move': pole_move,
            'consolidation_range': consolidation_range,
            'score': 75 if (flag_pattern and breakout) else 0
        }
    
    def _detect_wedge_breakout(self) -> Dict[str, Any]:
        """Detect wedge pattern breakout"""
        # Simplified wedge detection
        recent_data = self.data.tail(30)
        
        if len(recent_data) < 20:
            return {'detected': False, 'score': 0}
        
        highs = recent_data['High']
        lows = recent_data['Low']
        
        # Check for converging trend lines
        high_slope = np.polyfit(range(len(highs)), highs, 1)[0]
        low_slope = np.polyfit(range(len(lows)), lows, 1)[0]
        
        # Wedge patterns
        rising_wedge = high_slope > 0 and low_slope > 0 and high_slope < low_slope
        falling_wedge = high_slope < 0 and low_slope < 0 and high_slope > low_slope
        
        wedge_pattern = rising_wedge or falling_wedge
        
        current_price = self.data['Close'].iloc[-1]
        wedge_high = highs.max()
        wedge_low = lows.min()
        
        breakout = current_price > wedge_high or current_price < wedge_low
        
        return {
            'detected': wedge_pattern and breakout,
            'wedge_pattern': wedge_pattern,
            'rising_wedge': rising_wedge,
            'falling_wedge': falling_wedge,
            'breakout': breakout,
            'score': 65 if (wedge_pattern and breakout) else 0
        }
    
    # Scoring methods
    def _score_resistance_breakout(self, breakout_20: bool, breakout_50: bool, volume_conf: bool, touches: int) -> int:
        score = 0
        if breakout_20: score += 40
        if breakout_50: score += 30
        if volume_conf: score += 20
        if touches >= 3: score += 10
        return min(score, 100)
    
    def _score_support_breakdown(self, breakdown_20: bool, breakdown_50: bool, volume_conf: bool, touches: int) -> int:
        score = 0
        if breakdown_20: score += 40
        if breakdown_50: score += 30
        if volume_conf: score += 20
        if touches >= 3: score += 10
        return min(score, 100)
    
    def _score_bollinger_breakout(self, upper: bool, lower: bool, squeeze: bool, volume_conf: bool) -> int:
        score = 0
        if upper or lower: score += 50
        if squeeze: score += 25
        if volume_conf: score += 25
        return min(score, 100)
    
    def _score_volume_breakout(self, spike_2x: bool, spike_1_5x: bool, price_change: float) -> int:
        score = 0
        if spike_2x: score += 60
        elif spike_1_5x: score += 40
        if abs(price_change) > 0.03: score += 20
        if abs(price_change) > 0.05: score += 20
        return min(score, 100)
    
    def _score_consolidation_breakout(self, tight: bool, upside: bool, downside: bool, volume_conf: bool) -> int:
        score = 0
        if tight: score += 30
        if upside or downside: score += 40
        if volume_conf: score += 30
        return min(score, 100)
    
    def _score_momentum_breakout(self, rsi_bull: bool, rsi_bear: bool, macd_bull: bool, macd_bear: bool, momentum: float) -> int:
        score = 0
        if rsi_bull or rsi_bear: score += 25
        if macd_bull or macd_bear: score += 25
        if abs(momentum) > 0.05: score += 25
        if abs(momentum) > 0.10: score += 25
        return min(score, 100)
    
    def _score_gap_breakout(self, gap_up: bool, gap_down: bool, gap_size: float, filled: bool, volume_conf: bool) -> int:
        score = 0
        if gap_up or gap_down: score += 30
        if gap_size > 0.02: score += 20  # 2% gap
        if not filled: score += 25
        if volume_conf: score += 25
        return min(score, 100)
    
    def _determine_momentum_direction(self, rsi_bull: bool, rsi_bear: bool, macd_bull: bool, macd_bear: bool) -> str:
        bullish_signals = sum([rsi_bull, macd_bull])
        bearish_signals = sum([rsi_bear, macd_bear])
        
        if bullish_signals > bearish_signals:
            return 'Bullish'
        elif bearish_signals > bullish_signals:
            return 'Bearish'
        else:
            return 'Neutral'
    
    def _calculate_overall_score(self, breakout_analysis: Dict[str, Any]) -> float:
        """Calculate overall breakout score"""
        scores = []
        weights = {
            'resistance_breakouts': 0.20,
            'support_breakdowns': 0.15,
            'bollinger_breakouts': 0.15,
            'volume_breakouts': 0.15,
            'consolidation_breakouts': 0.15,
            'pattern_breakouts': 0.10,
            'momentum_breakouts': 0.08,
            'gap_breakouts': 0.02
        }
        
        weighted_score = 0
        total_weight = 0
        
        for breakout_type, weight in weights.items():
            if breakout_type in breakout_analysis:
                breakout_data = breakout_analysis[breakout_type]
                if isinstance(breakout_data, dict) and 'score' in breakout_data:
                    weighted_score += breakout_data['score'] * weight
                    total_weight += weight
        
        return weighted_score / total_weight if total_weight > 0 else 0
    
    def _determine_direction(self, breakout_analysis: Dict[str, Any]) -> str:
        """Determine overall breakout direction"""
        bullish_count = 0
        bearish_count = 0
        
        # Count bullish signals
        if breakout_analysis['resistance_breakouts'].get('detected'):
            bullish_count += 2
        if breakout_analysis['bollinger_breakouts'].get('upper_breakout'):
            bullish_count += 1
        if breakout_analysis['consolidation_breakouts'].get('upside_breakout'):
            bullish_count += 1
        if breakout_analysis['momentum_breakouts'].get('direction') == 'Bullish':
            bullish_count += 1
        if breakout_analysis['gap_breakouts'].get('gap_up'):
            bullish_count += 1
        
        # Count bearish signals
        if breakout_analysis['support_breakdowns'].get('detected'):
            bearish_count += 2
        if breakout_analysis['bollinger_breakouts'].get('lower_breakdown'):
            bearish_count += 1
        if breakout_analysis['consolidation_breakouts'].get('downside_breakdown'):
            bearish_count += 1
        if breakout_analysis['momentum_breakouts'].get('direction') == 'Bearish':
            bearish_count += 1
        if breakout_analysis['gap_breakouts'].get('gap_down'):
            bearish_count += 1
        
        if bullish_count > bearish_count:
            return 'Bullish'
        elif bearish_count > bullish_count:
            return 'Bearish'
        else:
            return 'Neutral'
    
    def _determine_strength(self, overall_score: float) -> str:
        """Determine breakout strength based on overall score"""
        if overall_score >= 80:
            return 'Very Strong'
        elif overall_score >= 60:
            return 'Strong'
        elif overall_score >= 40:
            return 'Moderate'
        elif overall_score >= 20:
            return 'Weak'
        else:
            return 'None'
    
    def _calculate_probability(self, breakout_analysis: Dict[str, Any]) -> float:
        """Calculate probability of successful breakout"""
        base_probability = min(breakout_analysis['overall_breakout_score'] / 100, 0.9)
        
        # Adjust based on volume confirmation
        volume_breakout = breakout_analysis['volume_breakouts']
        if volume_breakout.get('volume_confirmation', False):
            base_probability += 0.1
        
        # Adjust based on multiple confirmations
        confirmed_breakouts = sum([
            breakout_analysis['resistance_breakouts'].get('detected', False),
            breakout_analysis['bollinger_breakouts'].get('detected', False),
            breakout_analysis['consolidation_breakouts'].get('detected', False),
            breakout_analysis['pattern_breakouts'].get('detected', False)
        ])
        
        if confirmed_breakouts >= 2:
            base_probability += 0.05
        
        return min(base_probability, 0.95)  # Cap at 95%
    
    def get_breakout_summary(self) -> Dict[str, Any]:
        """Get a summary of all breakout analysis"""
        full_analysis = self.detect_all_breakouts()
        
        detected_breakouts = []
        for breakout_type, analysis in full_analysis.items():
            if isinstance(analysis, dict) and analysis.get('detected', False):
                detected_breakouts.append({
                    'type': breakout_type.replace('_', ' ').title(),
                    'direction': analysis.get('direction', 'Unknown'),
                    'score': analysis.get('score', 0),
                    'strength': analysis.get('strength', analysis.get('breakout_strength', 'Unknown'))
                })
        
        return {
            'overall_score': full_analysis['overall_breakout_score'],
            'direction': full_analysis['breakout_direction'],
            'strength': full_analysis['breakout_strength'],
            'probability': full_analysis['breakout_probability'],
            'detected_breakouts': detected_breakouts,
            'breakout_count': len(detected_breakouts),
            'recommendation': self._generate_breakout_recommendation(full_analysis)
        }
    
    def _generate_breakout_recommendation(self, analysis: Dict[str, Any]) -> str:
        """Generate trading recommendation based on breakout analysis"""
        score = analysis['overall_breakout_score']
        direction = analysis['breakout_direction']
        probability = analysis['breakout_probability']
        
        if score >= 70 and probability >= 0.7:
            if direction == 'Bullish':
                return "STRONG BUY - High probability bullish breakout detected"
            elif direction == 'Bearish':
                return "STRONG SELL - High probability bearish breakdown detected"
        elif score >= 50 and probability >= 0.6:
            if direction == 'Bullish':
                return "BUY - Moderate bullish breakout potential"
            elif direction == 'Bearish':
                return "SELL - Moderate bearish breakdown potential"
        elif score >= 30:
            return "WATCH - Potential breakout developing, wait for confirmation"
        else:
            return "HOLD - No significant breakout pattern detected"
