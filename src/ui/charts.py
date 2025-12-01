"""
Interactive charts and visualizations for stock analysis
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st
from typing import Dict, Any, Optional, List
import warnings

warnings.filterwarnings('ignore')


class ChartGenerator:
    """Generate interactive charts for stock analysis"""
    
    def __init__(self):
        self.default_colors = {
            'bullish': '#00ff88',
            'bearish': '#ff4444',
            'volume': '#1f77b4',
            'sma': '#ff7f0e',
            'ema': '#2ca02c',
            'rsi': '#d62728',
            'macd': '#9467bd',
            'bollinger': '#8c564b'
        }
        
        self.chart_config = {
            'width': 1000,
            'height': 600,
            'margin': dict(l=50, r=50, t=50, b=50)
        }
    
    def create_candlestick_chart(self, df: pd.DataFrame, title: str = "Stock Price Chart") -> go.Figure:
        """Create candlestick chart with volume"""
        if df.empty:
            return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5)
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=['Price', 'Volume'],
            vertical_spacing=0.1,
            row_heights=[0.7, 0.3],
            shared_xaxes=True
        )
        
        # Candlestick chart
        candlestick = go.Candlestick(
            x=df.index if 'Date' not in df.columns else df['Date'],
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name="Price",
            increasing_line_color=self.default_colors['bullish'],
            decreasing_line_color=self.default_colors['bearish']
        )
        
        fig.add_trace(candlestick, row=1, col=1)
        
        # Volume bars
        if 'Volume' in df.columns:
            colors = [self.default_colors['bullish'] if close >= open else self.default_colors['bearish'] 
                     for close, open in zip(df['Close'], df['Open'])]
            
            volume_bars = go.Bar(
                x=df.index if 'Date' not in df.columns else df['Date'],
                y=df['Volume'],
                name="Volume",
                marker_color=colors,
                opacity=0.7
            )
            
            fig.add_trace(volume_bars, row=2, col=1)
        
        # Update layout
        fig.update_layout(
            title=title,
            xaxis_rangeslider_visible=False,
            width=self.chart_config['width'],
            height=self.chart_config['height'],
            margin=self.chart_config['margin']
        )
        
        return fig
    
    def add_moving_averages(self, fig: go.Figure, df: pd.DataFrame, periods: List[int] = [20, 50, 200]) -> go.Figure:
        """Add moving averages to existing chart"""
        colors = ['orange', 'blue', 'red']
        
        for i, period in enumerate(periods):
            if f'SMA_{period}' in df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=df.index if 'Date' not in df.columns else df['Date'],
                        y=df[f'SMA_{period}'],
                        mode='lines',
                        name=f'SMA {period}',
                        line=dict(color=colors[i % len(colors)], width=2),
                        opacity=0.8
                    ),
                    row=1, col=1
                )
        
        return fig
    
    def add_bollinger_bands(self, fig: go.Figure, df: pd.DataFrame) -> go.Figure:
        """Add Bollinger Bands to existing chart"""
        if not all(col in df.columns for col in ['BB_Upper', 'BB_Middle', 'BB_Lower']):
            return fig
        
        x_data = df.index if 'Date' not in df.columns else df['Date']
        
        # Upper band
        fig.add_trace(
            go.Scatter(
                x=x_data,
                y=df['BB_Upper'],
                mode='lines',
                name='BB Upper',
                line=dict(color='gray', width=1),
                opacity=0.5
            ),
            row=1, col=1
        )
        
        # Lower band
        fig.add_trace(
            go.Scatter(
                x=x_data,
                y=df['BB_Lower'],
                mode='lines',
                name='BB Lower',
                line=dict(color='gray', width=1),
                fill='tonexty',
                fillcolor='rgba(128,128,128,0.1)',
                opacity=0.5
            ),
            row=1, col=1
        )
        
        # Middle band (SMA)
        fig.add_trace(
            go.Scatter(
                x=x_data,
                y=df['BB_Middle'],
                mode='lines',
                name='BB Middle',
                line=dict(color='gray', width=2, dash='dash'),
                opacity=0.7
            ),
            row=1, col=1
        )
        
        return fig
    
    def create_technical_indicators_chart(self, df: pd.DataFrame) -> go.Figure:
        """Create chart with technical indicators"""
        if df.empty:
            return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5)
        
        # Create subplots
        fig = make_subplots(
            rows=4, cols=1,
            subplot_titles=['Price & Moving Averages', 'RSI', 'MACD', 'Volume'],
            vertical_spacing=0.08,
            row_heights=[0.4, 0.2, 0.2, 0.2],
            shared_xaxes=True
        )
        
        x_data = df.index if 'Date' not in df.columns else df['Date']
        
        # 1. Price with moving averages
        candlestick = go.Candlestick(
            x=x_data,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name="Price",
            increasing_line_color=self.default_colors['bullish'],
            decreasing_line_color=self.default_colors['bearish']
        )
        fig.add_trace(candlestick, row=1, col=1)
        
        # Add moving averages
        for period, color in zip([20, 50], ['orange', 'blue']):
            if f'SMA_{period}' in df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=x_data,
                        y=df[f'SMA_{period}'],
                        mode='lines',
                        name=f'SMA {period}',
                        line=dict(color=color, width=2)
                    ),
                    row=1, col=1
                )
        
        # 2. RSI
        if 'RSI' in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=x_data,
                    y=df['RSI'],
                    mode='lines',
                    name='RSI',
                    line=dict(color=self.default_colors['rsi'], width=2)
                ),
                row=2, col=1
            )
            
            # RSI levels
            fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=2, col=1)
            fig.add_hline(y=50, line_dash="dash", line_color="gray", opacity=0.3, row=2, col=1)
        
        # 3. MACD
        if 'MACD' in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=x_data,
                    y=df['MACD'],
                    mode='lines',
                    name='MACD',
                    line=dict(color=self.default_colors['macd'], width=2)
                ),
                row=3, col=1
            )
            
            if 'MACD_Signal' in df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=x_data,
                        y=df['MACD_Signal'],
                        mode='lines',
                        name='MACD Signal',
                        line=dict(color='orange', width=2)
                    ),
                    row=3, col=1
                )
            
            if 'MACD_Histogram' in df.columns:
                colors = [self.default_colors['bullish'] if val >= 0 else self.default_colors['bearish'] 
                         for val in df['MACD_Histogram']]
                
                fig.add_trace(
                    go.Bar(
                        x=x_data,
                        y=df['MACD_Histogram'],
                        name='MACD Histogram',
                        marker_color=colors,
                        opacity=0.7
                    ),
                    row=3, col=1
                )
        
        # 4. Volume
        if 'Volume' in df.columns:
            colors = [self.default_colors['bullish'] if close >= open else self.default_colors['bearish'] 
                     for close, open in zip(df['Close'], df['Open'])]
            
            fig.add_trace(
                go.Bar(
                    x=x_data,
                    y=df['Volume'],
                    name='Volume',
                    marker_color=colors,
                    opacity=0.7
                ),
                row=4, col=1
            )
        
        # Update layout
        fig.update_layout(
            title="Technical Analysis Chart",
            xaxis_rangeslider_visible=False,
            width=self.chart_config['width'],
            height=800,
            margin=self.chart_config['margin']
        )
        
        return fig
    
    def create_pattern_chart(self, df: pd.DataFrame, patterns: Dict[str, List[Dict[str, Any]]]) -> go.Figure:
        """Create chart highlighting candlestick patterns"""
        fig = self.create_candlestick_chart(df, "Candlestick Patterns")
        
        x_data = df.index if 'Date' not in df.columns else df['Date']
        
        # Color mapping for different pattern types
        pattern_colors = {
            'hammer': 'green',
            'hanging_man': 'red',
            'doji': 'yellow',
            'bullish_engulfing': 'darkgreen',
            'bearish_engulfing': 'darkred',
            'morning_star': 'lightgreen',
            'evening_star': 'pink',
            'shooting_star': 'orange',
            'inverted_hammer': 'lightblue'
        }
        
        # Add pattern markers
        for pattern_name, occurrences in patterns.items():
            if not occurrences:
                continue
            
            color = pattern_colors.get(pattern_name, 'gray')
            
            pattern_x = []
            pattern_y = []
            pattern_text = []
            
            for occurrence in occurrences:
                idx = occurrence['index']
                if idx < len(df):
                    pattern_x.append(x_data.iloc[idx] if hasattr(x_data, 'iloc') else x_data[idx])
                    pattern_y.append(df['High'].iloc[idx] * 1.02)  # Slightly above high
                    pattern_text.append(f"{pattern_name}<br>Price: {occurrence['price']:.2f}")
            
            if pattern_x:
                fig.add_trace(
                    go.Scatter(
                        x=pattern_x,
                        y=pattern_y,
                        mode='markers+text',
                        name=pattern_name.replace('_', ' ').title(),
                        marker=dict(
                            symbol='triangle-up' if 'bullish' in pattern_name or pattern_name in ['hammer', 'morning_star'] else 'triangle-down',
                            size=12,
                            color=color,
                            line=dict(width=2, color='white')
                        ),
                        text=[name.replace('_', ' ') for name in [pattern_name] * len(pattern_x)],
                        textposition='top center',
                        hovertext=pattern_text,
                        hoverinfo='text'
                    ),
                    row=1, col=1
                )
        
        return fig
    
    def create_comparison_chart(self, data_dict: Dict[str, pd.DataFrame], title: str = "Stock Comparison") -> go.Figure:
        """Create comparison chart for multiple stocks"""
        fig = go.Figure()
        
        colors = ['blue', 'red', 'green', 'orange', 'purple', 'brown']
        
        for i, (symbol, df) in enumerate(data_dict.items()):
            if df.empty:
                continue
            
            # Normalize prices to percentage change from first day
            normalized_prices = (df['Close'] / df['Close'].iloc[0] - 1) * 100
            
            x_data = df.index if 'Date' not in df.columns else df['Date']
            
            fig.add_trace(
                go.Scatter(
                    x=x_data,
                    y=normalized_prices,
                    mode='lines',
                    name=symbol,
                    line=dict(color=colors[i % len(colors)], width=3)
                )
            )
        
        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Price Change (%)",
            width=self.chart_config['width'],
            height=self.chart_config['height'],
            margin=self.chart_config['margin'],
            hovermode='x unified'
        )
        
        return fig
    
    def create_correlation_heatmap(self, df: pd.DataFrame, columns: List[str] = None) -> go.Figure:
        """Create correlation heatmap"""
        if df.empty:
            return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5)
        
        if columns is None:
            # Select numeric columns
            numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            # Exclude index-like columns
            columns = [col for col in numeric_columns if not col.lower().startswith('date')]
        
        # Calculate correlation matrix
        corr_matrix = df[columns].corr()
        
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=np.round(corr_matrix.values, 2),
            texttemplate="%{text}",
            textfont={"size": 10},
            hoverongaps=False
        ))
        
        fig.update_layout(
            title="Correlation Heatmap",
            width=600,
            height=600,
            margin=dict(l=100, r=50, t=50, b=100)
        )
        
        return fig
    
    def create_performance_summary(self, df: pd.DataFrame, info: Dict[str, Any]) -> go.Figure:
        """Create performance summary chart"""
        if df.empty:
            return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5)
        
        # Calculate performance metrics
        current_price = df['Close'].iloc[-1]
        start_price = df['Close'].iloc[0]
        
        # Performance periods
        periods = {
            '1D': 1,
            '1W': 7,
            '1M': 30,
            '3M': 90,
            '6M': 180,
            'YTD': len(df)
        }
        
        performance_data = []
        
        for period_name, days in periods.items():
            if len(df) >= days:
                period_start_price = df['Close'].iloc[-days]
                period_return = ((current_price - period_start_price) / period_start_price) * 100
                performance_data.append({
                    'Period': period_name,
                    'Return': period_return
                })
        
        if not performance_data:
            return go.Figure().add_annotation(text="Insufficient data for performance analysis", x=0.5, y=0.5)
        
        perf_df = pd.DataFrame(performance_data)
        
        # Create bar chart
        colors = ['green' if ret >= 0 else 'red' for ret in perf_df['Return']]
        
        fig = go.Figure(data=[
            go.Bar(
                x=perf_df['Period'],
                y=perf_df['Return'],
                marker_color=colors,
                text=[f"{ret:.1f}%" for ret in perf_df['Return']],
                textposition='outside'
            )
        ])
        
        fig.update_layout(
            title=f"Performance Summary - {info.get('company_name', 'Stock')}",
            xaxis_title="Period",
            yaxis_title="Return (%)",
            width=600,
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        
        return fig


# Utility functions
def create_candlestick_chart(df: pd.DataFrame, title: str = "Stock Chart") -> go.Figure:
    """Create candlestick chart - utility function"""
    generator = ChartGenerator()
    return generator.create_candlestick_chart(df, title)


def create_technical_chart(df: pd.DataFrame) -> go.Figure:
    """Create technical analysis chart - utility function"""
    generator = ChartGenerator()
    return generator.create_technical_indicators_chart(df)
