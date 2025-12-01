"""
Machine learning models for stock price prediction and analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Tuple, List
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings

warnings.filterwarnings('ignore')


class StockMLModels:
    """Machine learning models for stock analysis and prediction"""
    
    def __init__(self):
        self.models = {
            'linear_regression': LinearRegression(),
            'random_forest': RandomForestRegressor(n_estimators=100, random_state=42),
            'gradient_boosting': GradientBoostingRegressor(n_estimators=100, random_state=42)
        }
        self.scalers = {}
        self.trained_models = {}
        self.feature_columns = []
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for machine learning models"""
        if df.empty:
            return df
        
        df_features = df.copy()
        
        # Price-based features
        df_features['price_change'] = df_features['Close'].pct_change()
        df_features['high_low_ratio'] = df_features['High'] / df_features['Low']
        df_features['open_close_ratio'] = df_features['Open'] / df_features['Close']
        
        # Volume features
        if 'Volume' in df_features.columns:
            df_features['volume_change'] = df_features['Volume'].pct_change()
            df_features['price_volume'] = df_features['Close'] * df_features['Volume']
            df_features['volume_ma'] = df_features['Volume'].rolling(window=5).mean()
        
        # Moving averages
        for window in [5, 10, 20]:
            df_features[f'sma_{window}'] = df_features['Close'].rolling(window=window).mean()
            df_features[f'price_sma_{window}_ratio'] = df_features['Close'] / df_features[f'sma_{window}']
        
        # Technical indicators
        df_features['rsi'] = self._calculate_rsi(df_features['Close'])
        df_features['macd'], df_features['macd_signal'] = self._calculate_macd(df_features['Close'])
        
        # Volatility
        df_features['volatility'] = df_features['Close'].rolling(window=10).std()
        
        # Lag features
        for lag in [1, 2, 3, 5]:
            df_features[f'close_lag_{lag}'] = df_features['Close'].shift(lag)
            df_features[f'volume_lag_{lag}'] = df_features['Volume'].shift(lag) if 'Volume' in df_features.columns else 0
        
        # Remove infinite and NaN values
        df_features = df_features.replace([np.inf, -np.inf], np.nan)
        df_features = df_features.dropna()
        
        return df_features
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _calculate_macd(self, prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series]:
        """Calculate MACD indicator"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        
        macd = ema_fast - ema_slow
        macd_signal = macd.ewm(span=signal).mean()
        
        return macd, macd_signal
    
    def prepare_training_data(self, df: pd.DataFrame, target_column: str = 'Close', 
                            prediction_days: int = 1) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare training data for machine learning models"""
        df_features = self.prepare_features(df)
        
        if len(df_features) < 50:  # Minimum data requirement
            raise ValueError("Insufficient data for training. Need at least 50 data points.")
        
        # Define feature columns (exclude target and date columns)
        exclude_columns = ['Date', 'Datetime', target_column] + [f'{target_column}_target']
        self.feature_columns = [col for col in df_features.columns if col not in exclude_columns]
        
        # Create target variable (future price)
        df_features[f'{target_column}_target'] = df_features[target_column].shift(-prediction_days)
        
        # Remove rows with NaN target values
        df_features = df_features.dropna()
        
        X = df_features[self.feature_columns].values
        y = df_features[f'{target_column}_target'].values
        
        return X, y
    
    def train_models(self, df: pd.DataFrame, target_column: str = 'Close', 
                    test_size: float = 0.2) -> Dict[str, Dict[str, float]]:
        """Train all machine learning models"""
        try:
            X, y = self.prepare_training_data(df, target_column)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42, shuffle=False
            )
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            self.scalers['feature_scaler'] = scaler
            
            results = {}
            
            for model_name, model in self.models.items():
                try:
                    # Train model
                    model.fit(X_train_scaled, y_train)
                    self.trained_models[model_name] = model
                    
                    # Make predictions
                    train_pred = model.predict(X_train_scaled)
                    test_pred = model.predict(X_test_scaled)
                    
                    # Calculate metrics
                    results[model_name] = {
                        'train_mse': mean_squared_error(y_train, train_pred),
                        'test_mse': mean_squared_error(y_test, test_pred),
                        'train_mae': mean_absolute_error(y_train, train_pred),
                        'test_mae': mean_absolute_error(y_test, test_pred),
                        'train_r2': r2_score(y_train, train_pred),
                        'test_r2': r2_score(y_test, test_pred),
                        'train_rmse': np.sqrt(mean_squared_error(y_train, train_pred)),
                        'test_rmse': np.sqrt(mean_squared_error(y_test, test_pred))
                    }
                    
                    print(f"✓ Trained {model_name} - Test R²: {results[model_name]['test_r2']:.4f}")
                    
                except Exception as e:
                    print(f"Error training {model_name}: {str(e)}")
                    results[model_name] = {'error': str(e)}
            
            return results
            
        except Exception as e:
            print(f"Error in training models: {str(e)}")
            return {'error': str(e)}
    
    def predict_next_price(self, df: pd.DataFrame, model_name: str = 'random_forest') -> Dict[str, Any]:
        """Predict next day's price using trained model"""
        try:
            if model_name not in self.trained_models:
                return {'error': f'Model {model_name} not trained'}
            
            if 'feature_scaler' not in self.scalers:
                return {'error': 'Feature scaler not available'}
            
            # Prepare features for the latest data point
            df_features = self.prepare_features(df)
            
            if df_features.empty or len(df_features) == 0:
                return {'error': 'No data available for prediction'}
            
            # Get latest features
            latest_features = df_features[self.feature_columns].iloc[-1:].values
            
            # Scale features
            latest_features_scaled = self.scalers['feature_scaler'].transform(latest_features)
            
            # Make prediction
            model = self.trained_models[model_name]
            prediction = model.predict(latest_features_scaled)[0]
            
            # Calculate confidence based on recent model performance
            current_price = df['Close'].iloc[-1]
            confidence = self._calculate_prediction_confidence(df, model_name)
            
            return {
                'predicted_price': float(prediction),
                'current_price': float(current_price),
                'change': float(prediction - current_price),
                'change_percent': float(((prediction - current_price) / current_price) * 100),
                'confidence': confidence,
                'model_used': model_name
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _calculate_prediction_confidence(self, df: pd.DataFrame, model_name: str) -> str:
        """Calculate prediction confidence based on recent accuracy"""
        try:
            if len(df) < 20:
                return "Low"
            
            # Use recent 10 days for confidence calculation
            recent_df = df.tail(15)
            X, y = self.prepare_training_data(recent_df)
            
            if len(X) < 5:
                return "Low"
            
            X_scaled = self.scalers['feature_scaler'].transform(X[:-1])  # Exclude last point
            y_actual = y[:-1]
            
            model = self.trained_models[model_name]
            predictions = model.predict(X_scaled)
            
            # Calculate MAPE (Mean Absolute Percentage Error)
            mape = np.mean(np.abs((y_actual - predictions) / y_actual)) * 100
            
            if mape < 2:
                return "High"
            elif mape < 5:
                return "Medium"
            else:
                return "Low"
                
        except:
            return "Low"
    
    def get_feature_importance(self, model_name: str = 'random_forest') -> Dict[str, float]:
        """Get feature importance from trained model"""
        if model_name not in self.trained_models:
            return {}
        
        model = self.trained_models[model_name]
        
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
            feature_importance = dict(zip(self.feature_columns, importances))
            
            # Sort by importance
            sorted_features = dict(sorted(feature_importance.items(), 
                                        key=lambda x: x[1], reverse=True))
            
            return sorted_features
        
        return {}
    
    def predict_trend(self, df: pd.DataFrame, days: int = 5) -> Dict[str, Any]:
        """Predict price trend for multiple days"""
        try:
            predictions = []
            current_df = df.copy()
            
            for day in range(days):
                prediction = self.predict_next_price(current_df, 'random_forest')
                
                if 'error' in prediction:
                    break
                
                predictions.append({
                    'day': day + 1,
                    'predicted_price': prediction['predicted_price'],
                    'change_percent': prediction['change_percent']
                })
                
                # Add predicted price to dataframe for next prediction
                new_row = current_df.iloc[-1:].copy()
                new_row['Close'] = prediction['predicted_price']
                current_df = pd.concat([current_df, new_row], ignore_index=True)
            
            if not predictions:
                return {'error': 'Unable to generate predictions'}
            
            # Analyze trend
            price_changes = [p['change_percent'] for p in predictions]
            avg_change = np.mean(price_changes)
            
            if avg_change > 2:
                trend = "Strong Bullish"
            elif avg_change > 0.5:
                trend = "Bullish"
            elif avg_change > -0.5:
                trend = "Neutral"
            elif avg_change > -2:
                trend = "Bearish"
            else:
                trend = "Strong Bearish"
            
            return {
                'predictions': predictions,
                'trend': trend,
                'avg_change_percent': avg_change,
                'total_days': len(predictions)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_model_summary(self) -> Dict[str, Any]:
        """Get summary of all trained models"""
        if not self.trained_models:
            return {'error': 'No models trained'}
        
        summary = {
            'total_models': len(self.trained_models),
            'available_models': list(self.trained_models.keys()),
            'feature_count': len(self.feature_columns),
            'features': self.feature_columns[:10]  # Top 10 features
        }
        
        # Get feature importance from best model
        if 'random_forest' in self.trained_models:
            feature_importance = self.get_feature_importance('random_forest')
            summary['top_features'] = dict(list(feature_importance.items())[:5])
        
        return summary


# Utility functions for backward compatibility
def train_prediction_models(df: pd.DataFrame) -> Dict[str, Any]:
    """Train prediction models - backward compatibility"""
    ml_models = StockMLModels()
    return ml_models.train_models(df)


def predict_stock_price(df: pd.DataFrame) -> Dict[str, Any]:
    """Predict stock price - backward compatibility"""
    ml_models = StockMLModels()
    ml_models.train_models(df)
    return ml_models.predict_next_price(df)
