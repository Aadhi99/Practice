"""
Candle Range Theory (CRT) Implementation
Based on modern price action concepts including:
- Range Analysis and Fibonacci Extensions
- Liquidity Concepts (Sweep, Break, Retest)
- Fair Value Gaps (FVG)
- Break of Structure (BOS)
- Previous Day/Week High/Low analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class CandleRangeTheory:
    """
    Comprehensive Candle Range Theory analysis implementation
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize CRT analyzer
        
        Args:
            data: OHLCV DataFrame with DatetimeIndex
        """
        self.data = data.copy()
        self.data.index = pd.to_datetime(self.data.index)
        
        # Fibonacci ratios for range extensions
        self.fib_ratios = [0.382, 0.618, 1.0, 1.272, 1.618, 2.0, 2.618, 3.14]
        
        # Analysis results
        self.ranges = []
        self.fair_value_gaps = []
        self.liquidity_levels = {}
        self.structure_breaks = []
        self.range_zones = []
        
        # Calculate additional data needed
        self._prepare_data()
    
    def _prepare_data(self):
        """Prepare additional data columns needed for CRT analysis"""
        
        # True Range for volatility analysis
        self.data['TR'] = np.maximum(
            self.data['High'] - self.data['Low'],
            np.maximum(
                np.abs(self.data['High'] - self.data['Close'].shift(1)),
                np.abs(self.data['Low'] - self.data['Close'].shift(1))
            )
        )
        
        # Average True Range
        self.data['ATR'] = self.data['TR'].rolling(window=14).mean()
        
        # Candle body and wick sizes
        self.data['Body_Size'] = np.abs(self.data['Close'] - self.data['Open'])
        self.data['Upper_Wick'] = self.data['High'] - np.maximum(self.data['Open'], self.data['Close'])
        self.data['Lower_Wick'] = np.minimum(self.data['Open'], self.data['Close']) - self.data['Low']
        
        # Candle types
        self.data['Bullish'] = self.data['Close'] > self.data['Open']
        self.data['Bearish'] = self.data['Close'] < self.data['Open']
        self.data['Doji'] = np.abs(self.data['Close'] - self.data['Open']) < (self.data['High'] - self.data['Low']) * 0.1
        
        # Range classification
        self.data['Range_Size'] = self.data['High'] - self.data['Low']
        self.data['Large_Range'] = self.data['Range_Size'] > self.data['ATR'] * 1.5
        self.data['Small_Range'] = self.data['Range_Size'] < self.data['ATR'] * 0.7
    
    def detect_fair_value_gaps(self, min_gap_ratio: float = 0.1) -> List[Dict]:
        """
        Detect Fair Value Gaps (FVG) - price imbalances that need to be filled
        
        Args:
            min_gap_ratio: Minimum gap size relative to ATR
            
        Returns:
            List of FVG dictionaries
        """
        fvgs = []
        
        for i in range(2, len(self.data)):
            current = self.data.iloc[i]
            previous = self.data.iloc[i-1]
            before_previous = self.data.iloc[i-2]
            
            # Bullish FVG: Current low > previous high, gap exists
            if (current['Low'] > before_previous['High'] and 
                current['Low'] > previous['High']):
                
                gap_size = current['Low'] - before_previous['High']
                if gap_size > current['ATR'] * min_gap_ratio:
                    fvgs.append({
                        'type': 'Bullish_FVG',
                        'start_index': i-2,
                        'end_index': i,
                        'upper_level': current['Low'],
                        'lower_level': before_previous['High'],
                        'gap_size': gap_size,
                        'timestamp': current.name,
                        'filled': False,
                        'strength': self._calculate_fvg_strength(i, 'bullish')
                    })
            
            # Bearish FVG: Current high < previous low, gap exists
            elif (current['High'] < before_previous['Low'] and 
                  current['High'] < previous['Low']):
                
                gap_size = before_previous['Low'] - current['High']
                if gap_size > current['ATR'] * min_gap_ratio:
                    fvgs.append({
                        'type': 'Bearish_FVG',
                        'start_index': i-2,
                        'end_index': i,
                        'upper_level': before_previous['Low'],
                        'lower_level': current['High'],
                        'gap_size': gap_size,
                        'timestamp': current.name,
                        'filled': False,
                        'strength': self._calculate_fvg_strength(i, 'bearish')
                    })
        
        self.fair_value_gaps = fvgs
        return fvgs
    
    def _calculate_fvg_strength(self, index: int, direction: str) -> str:
        """Calculate the strength of a Fair Value Gap"""
        current = self.data.iloc[index]
        
        # Volume-based strength (if volume data available)
        if 'Volume' in self.data.columns:
            avg_volume = self.data['Volume'].rolling(20).mean().iloc[index]
            current_volume = current['Volume']
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1
        else:
            volume_ratio = 1
        
        # Range-based strength
        range_ratio = current['Range_Size'] / current['ATR'] if current['ATR'] > 0 else 1
        
        # Combined strength score
        strength_score = (volume_ratio + range_ratio) / 2
        
        if strength_score > 2.0:
            return 'Strong'
        elif strength_score > 1.5:
            return 'Medium'
        else:
            return 'Weak'
    
    def detect_break_of_structure(self, lookback_period: int = 20) -> List[Dict]:
        """
        Detect Break of Structure (BOS) - confirms trend changes
        
        Args:
            lookback_period: Period to look back for structure levels
            
        Returns:
            List of BOS events
        """
        structure_breaks = []
        
        for i in range(lookback_period, len(self.data)):
            current = self.data.iloc[i]
            
            # Get recent highs and lows
            recent_data = self.data.iloc[i-lookback_period:i]
            recent_high = recent_data['High'].max()
            recent_low = recent_data['Low'].min()
            
            # Bullish BOS: Current close breaks above recent high
            if current['Close'] > recent_high and current['High'] > recent_high:
                structure_breaks.append({
                    'type': 'Bullish_BOS',
                    'index': i,
                    'timestamp': current.name,
                    'break_level': recent_high,
                    'current_price': current['Close'],
                    'strength': self._calculate_bos_strength(i, recent_high, 'bullish'),
                    'confirmation': current['Close'] > recent_high * 1.002  # 0.2% buffer
                })
            
            # Bearish BOS: Current close breaks below recent low
            elif current['Close'] < recent_low and current['Low'] < recent_low:
                structure_breaks.append({
                    'type': 'Bearish_BOS',
                    'index': i,
                    'timestamp': current.name,
                    'break_level': recent_low,
                    'current_price': current['Close'],
                    'strength': self._calculate_bos_strength(i, recent_low, 'bearish'),
                    'confirmation': current['Close'] < recent_low * 0.998  # 0.2% buffer
                })
        
        self.structure_breaks = structure_breaks
        return structure_breaks
    
    def _calculate_bos_strength(self, index: int, break_level: float, direction: str) -> str:
        """Calculate Break of Structure strength"""
        current = self.data.iloc[index]
        
        # Distance from break level
        if direction == 'bullish':
            distance_ratio = (current['Close'] - break_level) / break_level
        else:
            distance_ratio = (break_level - current['Close']) / break_level
        
        # Volume confirmation
        volume_strength = 1.0
        if 'Volume' in self.data.columns:
            avg_volume = self.data['Volume'].rolling(10).mean().iloc[index]
            if avg_volume > 0:
                volume_strength = current['Volume'] / avg_volume
        
        # Combined strength
        total_strength = distance_ratio * 100 + volume_strength
        
        if total_strength > 3.0:
            return 'Strong'
        elif total_strength > 1.5:
            return 'Medium'
        else:
            return 'Weak'
    
    def detect_liquidity_sweeps(self, lookback_period: int = 10) -> Dict[str, List]:
        """
        Detect liquidity sweeps of previous highs/lows
        
        Args:
            lookback_period: Period to identify previous levels
            
        Returns:
            Dictionary with sweep events
        """
        sweeps = {
            'high_sweeps': [],
            'low_sweeps': [],
            'daily_sweeps': [],
            'weekly_sweeps': []
        }
        
        for i in range(lookback_period, len(self.data)):
            current = self.data.iloc[i]
            
            # Recent high/low sweeps
            recent_data = self.data.iloc[i-lookback_period:i]
            recent_high = recent_data['High'].max()
            recent_low = recent_data['Low'].min()
            
            # High sweep detection
            if current['High'] > recent_high:
                sweeps['high_sweeps'].append({
                    'index': i,
                    'timestamp': current.name,
                    'swept_level': recent_high,
                    'sweep_high': current['High'],
                    'reaction': self._detect_sweep_reaction(i, 'high'),
                    'liquidity_grab': current['Close'] < recent_high  # Wick sweep
                })
            
            # Low sweep detection
            if current['Low'] < recent_low:
                sweeps['low_sweeps'].append({
                    'index': i,
                    'timestamp': current.name,
                    'swept_level': recent_low,
                    'sweep_low': current['Low'],
                    'reaction': self._detect_sweep_reaction(i, 'low'),
                    'liquidity_grab': current['Close'] > recent_low  # Wick sweep
                })
        
        # Detect daily and weekly level sweeps
        self._detect_time_frame_sweeps(sweeps)
        
        self.liquidity_levels = sweeps
        return sweeps
    
    def _detect_sweep_reaction(self, index: int, sweep_type: str) -> str:
        """Detect price reaction after liquidity sweep"""
        if index >= len(self.data) - 3:
            return 'Unknown'
        
        current = self.data.iloc[index]
        next_candles = self.data.iloc[index+1:index+4]
        
        if sweep_type == 'high':
            # Look for bearish reaction after high sweep
            bearish_candles = (next_candles['Close'] < next_candles['Open']).sum()
            if bearish_candles >= 2:
                return 'Strong_Bearish_Reaction'
            elif bearish_candles >= 1:
                return 'Weak_Bearish_Reaction'
        else:
            # Look for bullish reaction after low sweep
            bullish_candles = (next_candles['Close'] > next_candles['Open']).sum()
            if bullish_candles >= 2:
                return 'Strong_Bullish_Reaction'
            elif bullish_candles >= 1:
                return 'Weak_Bullish_Reaction'
        
        return 'No_Clear_Reaction'
    
    def _detect_time_frame_sweeps(self, sweeps: Dict):
        """Detect daily and weekly high/low sweeps"""
        # Group data by days and weeks
        daily_groups = self.data.groupby(self.data.index.date)
        
        daily_levels = []
        for date, group in daily_groups:
            daily_levels.append({
                'date': date,
                'high': group['High'].max(),
                'low': group['Low'].min(),
                'close': group['Close'].iloc[-1]
            })
        
        # Detect daily level sweeps
        for i, current_day in enumerate(daily_levels[1:], 1):
            previous_day = daily_levels[i-1]
            
            # Previous Day High (PDH) sweep
            if current_day['high'] > previous_day['high']:
                sweeps['daily_sweeps'].append({
                    'type': 'PDH_Sweep',
                    'date': current_day['date'],
                    'swept_level': previous_day['high'],
                    'sweep_level': current_day['high']
                })
            
            # Previous Day Low (PDL) sweep
            if current_day['low'] < previous_day['low']:
                sweeps['daily_sweeps'].append({
                    'type': 'PDL_Sweep',
                    'date': current_day['date'],
                    'swept_level': previous_day['low'],
                    'sweep_level': current_day['low']
                })
    
    def calculate_fibonacci_ranges(self, significant_candles_only: bool = True) -> List[Dict]:
        """
        Calculate Fibonacci-based range extensions for significant candles
        
        Args:
            significant_candles_only: Only calculate for large range candles
            
        Returns:
            List of Fibonacci range projections
        """
        fib_ranges = []
        
        for i in range(len(self.data)):
            candle = self.data.iloc[i]
            
            # Skip if not significant and filter is enabled
            if significant_candles_only and not candle['Large_Range']:
                continue
            
            candle_range = candle['High'] - candle['Low']
            
            # Calculate Fibonacci extensions from candle range
            for fib_ratio in self.fib_ratios:
                extension = candle_range * fib_ratio
                
                # Bullish extensions (from low)
                fib_ranges.append({
                    'index': i,
                    'timestamp': candle.name,
                    'type': 'Bullish_Extension',
                    'fib_ratio': fib_ratio,
                    'base_level': candle['Low'],
                    'extension_level': candle['Low'] + extension,
                    'range_size': candle_range,
                    'strength': 'Strong' if candle['Large_Range'] else 'Medium'
                })
                
                # Bearish extensions (from high)
                fib_ranges.append({
                    'index': i,
                    'timestamp': candle.name,
                    'type': 'Bearish_Extension',
                    'fib_ratio': fib_ratio,
                    'base_level': candle['High'],
                    'extension_level': candle['High'] - extension,
                    'range_size': candle_range,
                    'strength': 'Strong' if candle['Large_Range'] else 'Medium'
                })
        
        self.range_zones = fib_ranges
        return fib_ranges
    
    def detect_range_consolidations(self, min_period: int = 5, max_range_ratio: float = 0.5) -> List[Dict]:
        """
        Detect consolidation ranges where price is compressed
        
        Args:
            min_period: Minimum number of candles for consolidation
            max_range_ratio: Maximum range relative to ATR
            
        Returns:
            List of consolidation zones
        """
        consolidations = []
        
        i = 0
        while i < len(self.data) - min_period:
            # Check for potential consolidation start
            window = self.data.iloc[i:i+min_period]
            
            # Calculate range of the window
            window_high = window['High'].max()
            window_low = window['Low'].min()
            window_range = window_high - window_low
            avg_atr = window['ATR'].mean()
            
            # Check if range is compressed
            if window_range < avg_atr * max_range_ratio:
                # Extend the consolidation as far as possible
                end_index = i + min_period
                
                while end_index < len(self.data):
                    extended_window = self.data.iloc[i:end_index+1]
                    extended_high = extended_window['High'].max()
                    extended_low = extended_window['Low'].min()
                    extended_range = extended_high - extended_low
                    
                    if extended_range > avg_atr * max_range_ratio:
                        break
                    
                    end_index += 1
                
                # Record consolidation if significant
                if end_index - i >= min_period:
                    consolidations.append({
                        'start_index': i,
                        'end_index': end_index - 1,
                        'start_time': self.data.iloc[i].name,
                        'end_time': self.data.iloc[end_index-1].name,
                        'high': window_high,
                        'low': window_low,
                        'range': window_range,
                        'duration': end_index - i,
                        'compression_ratio': window_range / avg_atr,
                        'breakout_potential': self._assess_breakout_potential(i, end_index-1)
                    })
                
                i = end_index
            else:
                i += 1
        
        return consolidations
    
    def _assess_breakout_potential(self, start_idx: int, end_idx: int) -> str:
        """Assess breakout potential from consolidation"""
        consolidation_data = self.data.iloc[start_idx:end_idx+1]
        
        # Volume analysis (if available)
        volume_score = 0
        if 'Volume' in self.data.columns:
            avg_volume = consolidation_data['Volume'].mean()
            recent_volume = consolidation_data['Volume'].iloc[-3:].mean()
            if recent_volume > avg_volume * 1.2:
                volume_score += 1
        
        # Range compression analysis
        early_ranges = consolidation_data['Range_Size'].iloc[:len(consolidation_data)//2].mean()
        late_ranges = consolidation_data['Range_Size'].iloc[len(consolidation_data)//2:].mean()
        
        compression_score = 0
        if late_ranges < early_ranges * 0.8:
            compression_score += 1
        
        # Time factor
        time_score = 1 if len(consolidation_data) > 10 else 0
        
        total_score = volume_score + compression_score + time_score
        
        if total_score >= 3:
            return 'High'
        elif total_score >= 2:
            return 'Medium'
        else:
            return 'Low'
    
    def get_crt_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive CRT analysis summary
        
        Returns:
            Summary dictionary with all CRT insights
        """
        # Run all analyses
        fvgs = self.detect_fair_value_gaps()
        bos_events = self.detect_break_of_structure()
        liquidity_sweeps = self.detect_liquidity_sweeps()
        fib_ranges = self.calculate_fibonacci_ranges()
        consolidations = self.detect_range_consolidations()
        
        # Get recent signals (last 5 periods)
        recent_fvgs = [fvg for fvg in fvgs if fvg['end_index'] >= len(self.data) - 5]
        recent_bos = [bos for bos in bos_events if bos['index'] >= len(self.data) - 5]
        recent_sweeps = [sweep for sweep in liquidity_sweeps['high_sweeps'] + liquidity_sweeps['low_sweeps'] 
                        if sweep['index'] >= len(self.data) - 5]
        
        # Calculate overall CRT score
        crt_score = self._calculate_crt_score(fvgs, bos_events, liquidity_sweeps, consolidations)
        
        return {
            'crt_score': crt_score,
            'overall_bias': self._determine_market_bias(recent_bos, recent_sweeps),
            'key_levels': self._get_key_levels(),
            
            'fair_value_gaps': {
                'total_fvgs': len(fvgs),
                'recent_fvgs': len(recent_fvgs),
                'unfilled_fvgs': len([fvg for fvg in fvgs if not fvg['filled']]),
                'bullish_fvgs': len([fvg for fvg in recent_fvgs if fvg['type'] == 'Bullish_FVG']),
                'bearish_fvgs': len([fvg for fvg in recent_fvgs if fvg['type'] == 'Bearish_FVG'])
            },
            
            'structure_analysis': {
                'total_breaks': len(bos_events),
                'recent_breaks': len(recent_bos),
                'bullish_breaks': len([bos for bos in recent_bos if bos['type'] == 'Bullish_BOS']),
                'bearish_breaks': len([bos for bos in recent_bos if bos['type'] == 'Bearish_BOS']),
                'last_major_break': recent_bos[-1] if recent_bos else None
            },
            
            'liquidity_analysis': {
                'total_sweeps': len(liquidity_sweeps['high_sweeps']) + len(liquidity_sweeps['low_sweeps']),
                'recent_sweeps': len(recent_sweeps),
                'high_sweeps': len(liquidity_sweeps['high_sweeps']),
                'low_sweeps': len(liquidity_sweeps['low_sweeps']),
                'daily_sweeps': len(liquidity_sweeps['daily_sweeps'])
            },
            
            'range_analysis': {
                'total_fib_zones': len(fib_ranges),
                'active_consolidations': len(consolidations),
                'high_breakout_potential': len([c for c in consolidations if c['breakout_potential'] == 'High'])
            },
            
            'trading_recommendation': self._get_crt_recommendation(crt_score, recent_bos, recent_fvgs, recent_sweeps),
            'risk_levels': self._calculate_risk_levels(),
            'key_insights': self._generate_key_insights(recent_bos, recent_fvgs, recent_sweeps, consolidations)
        }
    
    def _calculate_crt_score(self, fvgs: List, bos_events: List, sweeps: Dict, consolidations: List) -> float:
        """Calculate overall CRT score (0-100)"""
        score = 50.0  # Base score
        
        # Recent activity bonus
        recent_activity = len([fvg for fvg in fvgs if fvg['end_index'] >= len(self.data) - 10])
        recent_activity += len([bos for bos in bos_events if bos['index'] >= len(self.data) - 10])
        score += min(recent_activity * 5, 30)
        
        # Structure clarity bonus
        clear_structure = len([bos for bos in bos_events if bos['strength'] == 'Strong'])
        score += min(clear_structure * 3, 15)
        
        # Liquidity sweep bonus
        successful_sweeps = len([s for s in sweeps['high_sweeps'] + sweeps['low_sweeps'] 
                               if 'Strong' in s.get('reaction', '')])
        score += min(successful_sweeps * 2, 10)
        
        return min(max(score, 0), 100)
    
    def _determine_market_bias(self, recent_bos: List, recent_sweeps: List) -> str:
        """Determine overall market bias from recent activity"""
        bullish_signals = len([bos for bos in recent_bos if bos['type'] == 'Bullish_BOS'])
        bearish_signals = len([bos for bos in recent_bos if bos['type'] == 'Bearish_BOS'])
        
        # Add sweep analysis
        for sweep in recent_sweeps:
            if 'Bullish_Reaction' in sweep.get('reaction', ''):
                bullish_signals += 1
            elif 'Bearish_Reaction' in sweep.get('reaction', ''):
                bearish_signals += 1
        
        if bullish_signals > bearish_signals:
            return 'Bullish'
        elif bearish_signals > bullish_signals:
            return 'Bearish'
        else:
            return 'Neutral'
    
    def _get_key_levels(self) -> Dict[str, float]:
        """Get key support and resistance levels from CRT analysis"""
        recent_data = self.data.tail(20)
        
        return {
            'daily_high': self.data.tail(1)['High'].iloc[0] if len(self.data) > 0 else 0,
            'daily_low': self.data.tail(1)['Low'].iloc[0] if len(self.data) > 0 else 0,
            'weekly_high': recent_data['High'].max(),
            'weekly_low': recent_data['Low'].min(),
            'current_price': self.data.tail(1)['Close'].iloc[0] if len(self.data) > 0 else 0
        }
    
    def _get_crt_recommendation(self, score: float, bos: List, fvgs: List, sweeps: List) -> str:
        """Generate trading recommendation based on CRT analysis"""
        if score >= 80:
            return 'STRONG BUY/SELL - High probability CRT setup detected'
        elif score >= 70:
            return 'BUY/SELL - Good CRT setup with confirmation'
        elif score >= 60:
            return 'WATCH - Potential CRT setup developing'
        elif score >= 40:
            return 'HOLD - Mixed CRT signals'
        else:
            return 'AVOID - No clear CRT setup'
    
    def _calculate_risk_levels(self) -> Dict[str, str]:
        """Calculate risk levels based on CRT analysis"""
        return {
            'overall_risk': 'Medium',
            'breakout_risk': 'Low' if len(self.detect_range_consolidations()) > 0 else 'Medium',
            'liquidity_risk': 'High' if len(self.liquidity_levels.get('high_sweeps', [])) > 3 else 'Medium'
        }
    
    def _generate_key_insights(self, bos: List, fvgs: List, sweeps: List, consolidations: List) -> List[str]:
        """Generate key insights from CRT analysis"""
        insights = []
        
        if len(bos) > 0:
            latest_bos = bos[-1]
            insights.append(f"Recent {latest_bos['type'].replace('_', ' ')} detected at {latest_bos['break_level']:.2f}")
        
        if len(fvgs) > 0:
            unfilled_fvgs = [fvg for fvg in fvgs if not fvg['filled']]
            if unfilled_fvgs:
                insights.append(f"{len(unfilled_fvgs)} unfilled Fair Value Gaps requiring attention")
        
        if len(sweeps) > 0:
            insights.append(f"Recent liquidity sweep detected - watch for potential reversal")
        
        if len(consolidations) > 0:
            high_potential = [c for c in consolidations if c['breakout_potential'] == 'High']
            if high_potential:
                insights.append(f"High breakout potential detected in {len(high_potential)} consolidation zones")
        
        if not insights:
            insights.append("No significant CRT patterns detected in recent price action")
        
        return insights

# Example usage and testing
if __name__ == "__main__":
    # Test with sample data
    try:
        import matplotlib.pyplot as plt
        MATPLOTLIB_AVAILABLE = True
    except ImportError:
        plt = None
        MATPLOTLIB_AVAILABLE = False
        print("Warning: matplotlib not available. Skipping chart generation.")
    
    print("🚀 Testing Candle Range Theory Implementation...")
    
    # Generate sample OHLCV data
    dates = pd.date_range(start='2024-01-01', end='2024-03-01', freq='D')
    np.random.seed(42)
    
    sample_data = pd.DataFrame({
        'Open': 100 + np.random.randn(len(dates)).cumsum() * 0.5,
        'High': 0,
        'Low': 0,
        'Close': 0,
        'Volume': np.random.randint(1000000, 5000000, len(dates))
    }, index=dates)
    
    # Generate OHLC from Open
    for i in range(len(sample_data)):
        open_price = sample_data.iloc[i]['Open']
        daily_range = abs(np.random.randn()) * 2
        
        sample_data.iloc[i, sample_data.columns.get_loc('High')] = open_price + daily_range * np.random.random()
        sample_data.iloc[i, sample_data.columns.get_loc('Low')] = open_price - daily_range * np.random.random()
        sample_data.iloc[i, sample_data.columns.get_loc('Close')] = open_price + np.random.randn() * 0.5
    
    # Test CRT analysis
    crt = CandleRangeTheory(sample_data)
    summary = crt.get_crt_summary()
    
    print(f"✅ CRT Analysis Complete!")
    print(f"CRT Score: {summary['crt_score']:.1f}/100")
    print(f"Market Bias: {summary['overall_bias']}")
    print(f"Total FVGs: {summary['fair_value_gaps']['total_fvgs']}")
    print(f"Structure Breaks: {summary['structure_analysis']['total_breaks']}")
    print(f"Liquidity Sweeps: {summary['liquidity_analysis']['total_sweeps']}")
    
    print("\n📋 Key Insights:")
    for insight in summary['key_insights']:
        print(f"  • {insight}")
    
    print(f"\n🎯 Recommendation: {summary['trading_recommendation']}")
