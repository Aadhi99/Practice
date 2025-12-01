import pandas as pd
import numpy as np
from typing import Dict, Any, List
from datetime import datetime
import config

class RecommendationEngine:
    """Engine to generate buy/sell recommendations based on multiple factors"""
    
    def __init__(self):
        self.weights = {
            'technical_analysis': 0.30,
            'candlestick_patterns': 0.20,
            'ml_prediction': 0.25,
            'volume_analysis': 0.15,
            'risk_assessment': 0.10
        }
    
    def analyze_technical_signals(self, technical_signals: Dict[str, str]) -> float:
        """
        Analyze technical indicators and return a score (0-100)
        
        Args:
            technical_signals: Dictionary of technical indicator signals
            
        Returns:
            Score from 0 (bearish) to 100 (bullish)
        """
        score = 50  # Neutral starting point
        
        # Moving Average signals
        ma_signal = technical_signals.get('MA_Trend', 'Neutral')
        if ma_signal == 'Bullish':
            score += 15
        elif ma_signal == 'Bearish':
            score -= 15
        
        # RSI signals
        rsi_signal = technical_signals.get('RSI', 'Neutral')
        if rsi_signal == 'Oversold':
            score += 10  # Buy opportunity
        elif rsi_signal == 'Overbought':
            score -= 10  # Sell signal
        
        # MACD signals
        macd_signal = technical_signals.get('MACD', 'Neutral')
        if macd_signal == 'Bullish':
            score += 10
        elif macd_signal == 'Bearish':
            score -= 10
        
        # Bollinger Bands signals
        bb_signal = technical_signals.get('Bollinger', 'Neutral')
        if bb_signal == 'Oversold':
            score += 8
        elif bb_signal == 'Overbought':
            score -= 8
        
        # Stochastic signals
        stoch_signal = technical_signals.get('Stochastic', 'Neutral')
        if stoch_signal == 'Oversold':
            score += 7
        elif stoch_signal == 'Overbought':
            score -= 7
        
        return max(0, min(100, score))
    
    def analyze_candlestick_signals(self, pattern_signals: Dict[str, Any]) -> float:
        """
        Analyze candlestick patterns and return a score (0-100)
        
        Args:
            pattern_signals: Dictionary with pattern analysis results
            
        Returns:
            Score from 0 (bearish) to 100 (bullish)
        """
        score = 50  # Neutral starting point
        
        overall_signal = pattern_signals.get('overall', 'Neutral')
        patterns_found = pattern_signals.get('patterns_found', [])
        
        # Overall pattern signal
        if overall_signal == 'Bullish':
            score += 20
        elif overall_signal == 'Bearish':
            score -= 20
        
        # Individual pattern weights
        pattern_weights = {
            'Hammer': 12,
            'Bullish_Engulfing': 15,
            'Morning_Star': 18,
            'Three_White_Soldiers': 20,
            'Hanging_Man': -12,
            'Bearish_Engulfing': -15,
            'Evening_Star': -18,
            'Three_Black_Crows': -20,
            'Shooting_Star': -10,
            'Doji': 0  # Neutral
        }
        
        # Apply pattern-specific adjustments
        for pattern_info in patterns_found:
            pattern_name = pattern_info.split(' ')[0]
            if pattern_name in pattern_weights:
                adjustment = pattern_weights[pattern_name]
                # Reduce impact if multiple patterns (avoid over-weighting)
                adjustment = adjustment * 0.7 if len(patterns_found) > 2 else adjustment
                score += adjustment
        
        return max(0, min(100, score))
    
    def analyze_ml_prediction(self, current_price: float, predictions: Dict[str, float]) -> float:
        """
        Analyze ML predictions and return a score (0-100)
        
        Args:
            current_price: Current stock price
            predictions: Dictionary of model predictions
            
        Returns:
            Score from 0 (bearish) to 100 (bullish)
        """
        if not predictions or 'ensemble' not in predictions:
            return 50  # Neutral if no predictions
        
        predicted_price = predictions['ensemble']
        
        # Calculate expected return
        expected_return = (predicted_price - current_price) / current_price
        
        # Convert return to score
        if expected_return > 0.05:  # > 5% gain
            score = 80
        elif expected_return > 0.02:  # > 2% gain
            score = 70
        elif expected_return > 0:  # Any gain
            score = 60
        elif expected_return > -0.02:  # Small loss
            score = 40
        elif expected_return > -0.05:  # Moderate loss
            score = 30
        else:  # Large loss
            score = 20
        
        # Adjust based on prediction confidence
        confidence_scores = []
        for model_type in ['random_forest', 'gradient_boosting', 'lstm']:
            if model_type in predictions:
                # Simple confidence based on prediction consistency
                model_return = (predictions[model_type] - current_price) / current_price
                if abs(model_return - expected_return) < 0.01:  # Consistent predictions
                    confidence_scores.append(0.8)
                else:
                    confidence_scores.append(0.6)
        
        avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.5
        
        # Adjust score based on confidence
        if avg_confidence > 0.7:
            score = score  # Keep original score
        else:
            score = 50 + (score - 50) * avg_confidence  # Move towards neutral
        
        return max(0, min(100, score))
    
    def analyze_volume_signals(self, data: pd.DataFrame) -> float:
        """
        Analyze volume patterns and return a score (0-100)
        
        Args:
            data: DataFrame with price and volume data
            
        Returns:
            Score from 0 (bearish) to 100 (bullish)
        """
        if len(data) < 20:
            return 50  # Neutral if insufficient data
        
        score = 50  # Neutral starting point
        recent_data = data.tail(10)
        
        # Volume trend analysis
        volume_sma_20 = data['Volume'].rolling(20).mean().iloc[-1]
        current_volume = data['Volume'].iloc[-1]
        
        # High volume with price increase is bullish
        price_change = data['Close'].pct_change().iloc[-1]
        
        if current_volume > volume_sma_20 * 1.5:  # Significantly high volume
            if price_change > 0.02:  # Price up with high volume
                score += 20
            elif price_change < -0.02:  # Price down with high volume (bearish)
                score -= 15
        
        # Volume pattern analysis
        volume_trend = recent_data['Volume'].pct_change().mean()
        if volume_trend > 0.1:  # Increasing volume trend
            score += 10
        elif volume_trend < -0.1:  # Decreasing volume trend
            score -= 5
        
        # Price-volume relationship
        price_volume_corr = recent_data['Close'].pct_change().corr(recent_data['Volume'].pct_change())
        if not np.isnan(price_volume_corr):
            if price_volume_corr > 0.3:  # Positive correlation
                score += 10
            elif price_volume_corr < -0.3:  # Negative correlation (divergence)
                score -= 10
        
        return max(0, min(100, score))
    
    def assess_risk_factors(self, data: pd.DataFrame, volatility_metrics: Dict[str, float]) -> float:
        """
        Assess risk factors and return a score (0-100)
        Lower risk = higher score
        
        Args:
            data: DataFrame with price data
            volatility_metrics: Dictionary with volatility metrics
            
        Returns:
            Score from 0 (high risk) to 100 (low risk)
        """
        score = 50  # Neutral starting point
        
        # Volatility assessment
        price_volatility = volatility_metrics.get('price_volatility', 0)
        if price_volatility < 1:  # Low volatility
            score += 15
        elif price_volatility > 3:  # High volatility
            score -= 15
        
        # ATR assessment
        atr = volatility_metrics.get('atr', 0)
        current_price = data['Close'].iloc[-1]
        atr_percentage = (atr / current_price) * 100 if current_price > 0 else 0
        
        if atr_percentage < 2:  # Low ATR
            score += 10
        elif atr_percentage > 5:  # High ATR
            score -= 10
        
        # Drawdown analysis
        rolling_max = data['Close'].rolling(30).max()
        drawdown = ((data['Close'] - rolling_max) / rolling_max * 100).iloc[-1]
        
        if drawdown > -5:  # Small drawdown
            score += 10
        elif drawdown < -15:  # Large drawdown
            score -= 15
        
        # Support/resistance distance
        recent_high = data['High'].tail(20).max()
        recent_low = data['Low'].tail(20).min()
        current_price = data['Close'].iloc[-1]
        
        # Position within recent range
        range_position = (current_price - recent_low) / (recent_high - recent_low) if recent_high > recent_low else 0.5
        
        if 0.3 <= range_position <= 0.7:  # Middle of range (safer)
            score += 5
        elif range_position > 0.9 or range_position < 0.1:  # Near extremes (riskier)
            score -= 10
        
        return max(0, min(100, score))
    
    def analyze_crt_signals(self, crt_analysis: Dict[str, Any]) -> float:
        """
        Analyze Candle Range Theory signals and return a score (0-100)
        
        Args:
            crt_analysis: CRT analysis results dictionary
            
        Returns:
            Score from 0 (bearish) to 100 (bullish)
        """
        score = 50  # Neutral starting point
        
        # CRT Score influence
        crt_score = crt_analysis.get('crt_score', 50)
        score += (crt_score - 50) * 0.4  # Scale influence
        
        # Market bias influence
        bias = crt_analysis.get('overall_bias', 'Neutral')
        if bias == 'Bullish':
            score += 15
        elif bias == 'Bearish':
            score -= 15
        
        # Fair Value Gaps influence
        fvg_data = crt_analysis.get('fair_value_gaps', {})
        recent_bullish_fvgs = fvg_data.get('bullish_fvgs', 0)
        recent_bearish_fvgs = fvg_data.get('bearish_fvgs', 0)
        
        if recent_bullish_fvgs > recent_bearish_fvgs:
            score += 8
        elif recent_bearish_fvgs > recent_bullish_fvgs:
            score -= 8
        
        # Structure breaks influence
        structure_data = crt_analysis.get('structure_analysis', {})
        last_break = structure_data.get('last_major_break')
        if last_break:
            if 'Bullish' in last_break.get('type', ''):
                score += 10
            elif 'Bearish' in last_break.get('type', ''):
                score -= 10
        
        # Liquidity analysis influence
        liquidity_data = crt_analysis.get('liquidity_analysis', {})
        recent_sweeps = liquidity_data.get('recent_sweeps', 0)
        if recent_sweeps > 2:  # High liquidity activity
            score += 5
        
        # Range analysis influence
        range_data = crt_analysis.get('range_analysis', {})
        high_breakout_potential = range_data.get('high_breakout_potential', 0)
        if high_breakout_potential > 0:
            score += 8
        
        return max(0, min(100, score))
    
    def generate_recommendation(self, 
                              technical_signals: Dict[str, str],
                              pattern_signals: Dict[str, Any],
                              current_price: float,
                              predictions: Dict[str, float],
                              data: pd.DataFrame,
                              volatility_metrics: Dict[str, float],
                              crt_analysis: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generate comprehensive buy/sell recommendation
        
        Returns:
            Dictionary with recommendation details
        """
        
        # Calculate individual scores
        tech_score = self.analyze_technical_signals(technical_signals)
        pattern_score = self.analyze_candlestick_signals(pattern_signals)
        ml_score = self.analyze_ml_prediction(current_price, predictions)
        volume_score = self.analyze_volume_signals(data)
        risk_score = self.assess_risk_factors(data, volatility_metrics)
        
        # Add CRT analysis if available
        crt_score = 50  # Default neutral
        if crt_analysis:
            crt_score = self.analyze_crt_signals(crt_analysis)
        
        # Updated weights to include CRT
        weights = {
            'technical_analysis': 0.25,
            'candlestick_patterns': 0.15,
            'ml_prediction': 0.20,
            'volume_analysis': 0.15,
            'risk_assessment': 0.10,
            'crt_analysis': 0.15
        }
        
        # Calculate weighted overall score
        overall_score = (
            tech_score * weights['technical_analysis'] +
            pattern_score * weights['candlestick_patterns'] +
            ml_score * weights['ml_prediction'] +
            volume_score * weights['volume_analysis'] +
            risk_score * weights['risk_assessment'] +
            crt_score * weights['crt_analysis']
        )
        
        # Determine recommendation
        if overall_score >= config.STRONG_BUY_THRESHOLD * 100:
            recommendation = "STRONG BUY"
            confidence = "High"
        elif overall_score >= config.BUY_THRESHOLD * 100:
            recommendation = "BUY"
            confidence = "Medium" if overall_score >= 75 else "Low"
        elif overall_score <= config.STRONG_SELL_THRESHOLD * 100:
            recommendation = "STRONG SELL"
            confidence = "High"
        elif overall_score <= config.SELL_THRESHOLD * 100:
            recommendation = "SELL"
            confidence = "Medium" if overall_score <= 25 else "Low"
        else:
            recommendation = "HOLD"
            confidence = "Medium"
        
        # Calculate target prices
        target_price = None
        stop_loss = None
        
        if 'ensemble' in predictions:
            target_price = predictions['ensemble']
            
            if recommendation in ["BUY", "STRONG BUY"]:
                stop_loss = current_price * (1 - config.STOP_LOSS_PERCENTAGE / 100)
            elif recommendation in ["SELL", "STRONG SELL"]:
                stop_loss = current_price * (1 + config.STOP_LOSS_PERCENTAGE / 100)
        
        # Risk assessment
        risk_level = "Low" if risk_score > 70 else "Medium" if risk_score > 40 else "High"
        
        return {
            'recommendation': recommendation,
            'confidence': confidence,
            'overall_score': round(overall_score, 2),
            'component_scores': {
                'technical_analysis': round(tech_score, 2),
                'candlestick_patterns': round(pattern_score, 2),
                'ml_prediction': round(ml_score, 2),
                'volume_analysis': round(volume_score, 2),
                'risk_assessment': round(risk_score, 2),
                'crt_analysis': round(crt_score, 2)
            },
            'target_price': round(target_price, 2) if target_price else None,
            'stop_loss': round(stop_loss, 2) if stop_loss else None,
            'risk_level': risk_level,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'reasoning': self._generate_reasoning(tech_score, pattern_score, ml_score, volume_score, risk_score, crt_score)
        }
    
    def _generate_reasoning(self, tech_score: float, pattern_score: float, 
                          ml_score: float, volume_score: float, risk_score: float, crt_score: float) -> str:
        """Generate human-readable reasoning for the recommendation"""
        
        reasons = []
        
        # Technical analysis
        if tech_score > 70:
            reasons.append("Strong technical indicators support upward movement")
        elif tech_score < 30:
            reasons.append("Technical indicators suggest downward pressure")
        
        # Patterns
        if pattern_score > 70:
            reasons.append("Bullish candlestick patterns identified")
        elif pattern_score < 30:
            reasons.append("Bearish candlestick patterns detected")
        
        # ML prediction
        if ml_score > 70:
            reasons.append("Machine learning models predict price appreciation")
        elif ml_score < 30:
            reasons.append("Machine learning models predict price decline")
        
        # Volume
        if volume_score > 70:
            reasons.append("Volume patterns support the trend")
        elif volume_score < 30:
            reasons.append("Volume patterns show weakness")
        
        # Risk
        if risk_score > 70:
            reasons.append("Low risk environment")
        elif risk_score < 30:
            reasons.append("High risk environment - exercise caution")
        
        # CRT analysis
        if crt_score > 70:
            reasons.append("Candle Range Theory supports bullish bias")
        elif crt_score < 30:
            reasons.append("Candle Range Theory indicates bearish pressure")
        elif crt_score > 60:
            reasons.append("CRT shows potential for upward movement")
        elif crt_score < 40:
            reasons.append("CRT patterns suggest downward risk")
        
        return ". ".join(reasons) if reasons else "Mixed signals across all indicators"
    
    def get_position_sizing_suggestion(self, recommendation: str, risk_level: str, 
                                     portfolio_value: float = 10000) -> Dict[str, Any]:
        """
        Suggest position sizing based on recommendation and risk
        
        Args:
            recommendation: Buy/Sell recommendation
            risk_level: Risk assessment (Low/Medium/High)
            portfolio_value: Total portfolio value
            
        Returns:
            Position sizing suggestions
        """
        
        # Base position sizes
        base_sizes = {
            "STRONG BUY": 0.10,  # 10% of portfolio
            "BUY": 0.07,         # 7% of portfolio
            "HOLD": 0.00,        # No new position
            "SELL": 0.00,        # Close position
            "STRONG SELL": 0.00  # Close position
        }
        
        # Risk adjustments
        risk_multipliers = {
            "Low": 1.2,
            "Medium": 1.0,
            "High": 0.6
        }
        
        base_size = base_sizes.get(recommendation, 0.0)
        risk_multiplier = risk_multipliers.get(risk_level, 1.0)
        
        suggested_percentage = base_size * risk_multiplier
        suggested_value = portfolio_value * suggested_percentage
        
        return {
            'suggested_percentage': round(suggested_percentage * 100, 2),
            'suggested_value': round(suggested_value, 2),
            'max_risk_per_trade': config.MAX_RISK_PERCENTAGE,
            'position_type': 'Long' if recommendation in ["BUY", "STRONG BUY"] else 'None'
        }
