"""
Streamlit dashboard components for the Indian stock analysis application
"""

import warnings
warnings.filterwarnings('ignore')

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import sys
import os

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import modules with error handling
try:
    from src.data.fetcher import DataFetcher
    from src.analysis.technical import TechnicalAnalyzer
    from src.analysis.patterns import PatternRecognizer
    from src.ml.models import StockMLModels
    from src.ui.charts import ChartGenerator
except ImportError as e:
    # Create fallback classes to prevent crashes
    class DataFetcher:
        def get_popular_stocks(self): return []
        def search_stocks(self, query, limit=10): return []
        def get_market_status(self): return {'status': 'Unknown', 'is_open': False}
        def fetch_yahoo_data(self, symbol, period): return pd.DataFrame()
        def fetch_stock_info(self, symbol): return {}
    
    class TechnicalAnalyzer:
        def calculate_all_indicators(self, df): return df
        def get_technical_summary(self, df): return {}
        def get_support_resistance(self, df): return {'support': [], 'resistance': []}
    
    class PatternRecognizer:
        def detect_patterns(self, df): return {}
        def get_pattern_summary(self, df): return {}
    
    class StockMLModels:
        def train_models(self, df): return {}
        def predict_next_price(self, df): return {}
        def get_feature_importance(self): return {}
    
    class ChartGenerator:
        def create_candlestick_chart(self, df, title): return None
        def create_technical_indicators_chart(self, df): return None
        def create_pattern_chart(self, df, patterns): return None
        def create_performance_summary(self, df, info): return None


class StockDashboard:
    """Main dashboard class for the Streamlit application"""
    
    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.technical_analyzer = TechnicalAnalyzer()
        self.pattern_recognizer = PatternRecognizer()
        self.ml_models = StockMLModels()
        self.chart_generator = ChartGenerator()
        
        # Initialize session state
        self._init_session_state()
    
    def _init_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'selected_stock' not in st.session_state:
            st.session_state.selected_stock = None
        if 'stock_data' not in st.session_state:
            st.session_state.stock_data = None
        if 'analysis_results' not in st.session_state:
            st.session_state.analysis_results = {}
        if 'ml_trained' not in st.session_state:
            st.session_state.ml_trained = False
    
    def render_header(self):
        """Render application header"""
        st.set_page_config(
            page_title="Indian Stock Analysis Platform",
            page_icon="📈",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        st.title("📈 Indian Stock Analysis Platform")
        st.markdown("---")
        
        # Market status
        market_status = self.data_fetcher.get_market_status()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            status_color = "🟢" if market_status.get('is_open', False) else "🔴"
            st.metric("Market Status", f"{status_color} {market_status.get('status', 'Unknown')}")
        
        with col2:
            st.metric("Current Time", market_status.get('current_time', 'N/A'))
        
        with col3:
            st.metric("Market Hours", f"{market_status.get('market_open', '9:15')} - {market_status.get('market_close', '15:30')}")
        
        with col4:
            if st.session_state.selected_stock:
                st.metric("Selected Stock", st.session_state.selected_stock)
    
    def render_sidebar(self):
        """Render sidebar with stock selection and controls"""
        with st.sidebar:
            st.header("🔍 Stock Selection")
            
            # Search functionality
            search_query = st.text_input(
                "Search stocks...",
                placeholder="Type stock name or symbol",
                help="Search for Indian stocks by name or symbol"
            )
            
            # Real-time search suggestions
            if search_query:
                suggestions = self.data_fetcher.search_stocks(search_query, limit=10)
                
                if suggestions:
                    st.write("**Suggestions:**")
                    for stock in suggestions:
                        if st.button(
                            f"{stock['symbol'].replace('.NS', '')} - {stock['name']}",
                            key=f"suggest_{stock['symbol']}",
                            help=f"Sector: {stock['sector']}"
                        ):
                            st.session_state.selected_stock = stock['symbol']
                            st.rerun()
                else:
                    st.info("No matching stocks found")
            
            st.markdown("---")
            
            # Popular stocks
            st.subheader("📊 Popular Stocks")
            popular_stocks = self.data_fetcher.get_popular_stocks()
            
            # Group by sector
            sectors = {}
            for stock in popular_stocks:
                sector = stock['sector']
                if sector not in sectors:
                    sectors[sector] = []
                sectors[sector].append(stock)
            
            for sector, stocks in sectors.items():
                with st.expander(f"🏢 {sector}"):
                    for stock in stocks[:5]:  # Limit to 5 per sector
                        if st.button(
                            f"{stock['symbol'].replace('.NS', '')} - {stock['name'][:20]}...",
                            key=f"popular_{stock['symbol']}"
                        ):
                            st.session_state.selected_stock = stock['symbol']
                            st.rerun()
            
            st.markdown("---")
            
            # Analysis settings
            st.subheader("⚙️ Analysis Settings")
            
            time_period = st.selectbox(
                "Time Period",
                ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
                index=2,
                help="Select the time period for analysis"
            )
            
            analysis_type = st.multiselect(
                "Analysis Types",
                ["Technical Analysis", "Pattern Recognition", "ML Prediction", "Fundamental Analysis"],
                default=["Technical Analysis", "Pattern Recognition"],
                help="Select types of analysis to perform"
            )
            
            # Analyze button
            if st.session_state.selected_stock and st.button("🔍 Analyze Stock", type="primary"):
                self._analyze_stock(st.session_state.selected_stock, time_period, analysis_type)
    
    def _analyze_stock(self, symbol: str, period: str, analysis_types: List[str]):
        """Analyze selected stock"""
        with st.spinner(f"Analyzing {symbol}..."):
            try:
                # Fetch data
                stock_data = self.data_fetcher.fetch_yahoo_data(symbol, period)
                stock_info = self.data_fetcher.fetch_stock_info(symbol)
                
                if stock_data.empty:
                    st.error(f"No data found for {symbol}")
                    return
                
                st.session_state.stock_data = stock_data
                st.session_state.analysis_results = {'info': stock_info}
                
                # Perform selected analyses
                if "Technical Analysis" in analysis_types:
                    stock_data = self.technical_analyzer.calculate_all_indicators(stock_data)
                    technical_summary = self.technical_analyzer.get_technical_summary(stock_data)
                    st.session_state.analysis_results['technical'] = technical_summary
                
                if "Pattern Recognition" in analysis_types:
                    patterns = self.pattern_recognizer.detect_patterns(stock_data)
                    pattern_summary = self.pattern_recognizer.get_pattern_summary(stock_data)
                    st.session_state.analysis_results['patterns'] = patterns
                    st.session_state.analysis_results['pattern_summary'] = pattern_summary
                
                if "ML Prediction" in analysis_types:
                    ml_results = self.ml_models.train_models(stock_data)
                    prediction = self.ml_models.predict_next_price(stock_data)
                    trend_prediction = self.ml_models.predict_trend(stock_data)
                    
                    st.session_state.analysis_results['ml_results'] = ml_results
                    st.session_state.analysis_results['prediction'] = prediction
                    st.session_state.analysis_results['trend'] = trend_prediction
                    st.session_state.ml_trained = True
                
                st.session_state.stock_data = stock_data
                st.success(f"✅ Analysis completed for {symbol}")
                
            except Exception as e:
                st.error(f"Error analyzing {symbol}: {str(e)}")
    
    def render_main_content(self):
        """Render main content area"""
        if not st.session_state.selected_stock:
            self._render_welcome_screen()
            return
        
        if st.session_state.stock_data is None:
            st.info("Please click 'Analyze Stock' to start analysis")
            return
        
        # Tabs for different views
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Overview", "📈 Technical Analysis", "🕯️ Patterns", "🤖 ML Predictions", "📋 Detailed Data"
        ])
        
        with tab1:
            self._render_overview_tab()
        
        with tab2:
            self._render_technical_tab()
        
        with tab3:
            self._render_patterns_tab()
        
        with tab4:
            self._render_ml_tab()
        
        with tab5:
            self._render_data_tab()
    
    def _render_welcome_screen(self):
        """Render welcome screen when no stock is selected"""
        st.markdown("""
        # Welcome to Indian Stock Analysis Platform! 🚀
        
        ### Getting Started:
        1. **Search for a stock** using the search box in the sidebar
        2. **Select from popular stocks** organized by sector
        3. **Choose analysis types** and time period
        4. **Click "Analyze Stock"** to get comprehensive insights
        
        ### Features:
        - 📈 **Technical Analysis**: RSI, MACD, Bollinger Bands, Moving Averages
        - 🕯️ **Pattern Recognition**: Candlestick patterns and formations  
        - 🤖 **ML Predictions**: Machine learning-based price predictions
        - 📊 **Interactive Charts**: Detailed visualizations and insights
        - 📋 **Fundamental Data**: Company information and metrics
        
        ### Supported Stocks:
        All NSE-listed Indian stocks including major indices like NIFTY 50, SENSEX components, 
        and popular stocks across IT, Banking, Pharmaceutical, Auto, and other sectors.
        """)
        
        # Show some market highlights
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🔥 Popular IT Stocks")
            it_stocks = ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS"]
            for stock in it_stocks:
                st.markdown(f"- {stock.replace('.NS', '')}")
        
        with col2:
            st.markdown("### 🏦 Popular Banking Stocks")
            bank_stocks = ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "AXISBANK.NS"]
            for stock in bank_stocks:
                st.markdown(f"- {stock.replace('.NS', '')}")
    
    def _render_overview_tab(self):
        """Render overview tab"""
        if 'info' not in st.session_state.analysis_results:
            st.info("Stock information not available")
            return
        
        info = st.session_state.analysis_results['info']
        data = st.session_state.stock_data
        
        # Company info header
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.markdown(f"## {info.get('company_name', 'N/A')}")
            st.markdown(f"**Symbol:** {info.get('symbol', 'N/A')}")
            st.markdown(f"**Sector:** {info.get('sector', 'N/A')} | **Industry:** {info.get('industry', 'N/A')}")
        
        with col2:
            current_price = data['Close'].iloc[-1]
            prev_price = data['Close'].iloc[-2]
            change = current_price - prev_price
            change_pct = (change / prev_price) * 100
            
            st.metric(
                "Current Price",
                f"₹{current_price:.2f}",
                delta=f"{change:+.2f} ({change_pct:+.2f}%)"
            )
        
        with col3:
            volume = data['Volume'].iloc[-1]
            avg_volume = data['Volume'].tail(20).mean()
            volume_change = ((volume - avg_volume) / avg_volume) * 100
            
            st.metric(
                "Volume",
                f"{volume:,.0f}",
                delta=f"{volume_change:+.1f}% vs avg"
            )
        
        # Key metrics
        st.markdown("### 📊 Key Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("52W High", f"₹{info.get('fifty_two_week_high', 0):.2f}")
            st.metric("Market Cap", f"₹{info.get('market_cap', 0)/10000000:.0f}Cr" if info.get('market_cap') else "N/A")
        
        with col2:
            st.metric("52W Low", f"₹{info.get('fifty_two_week_low', 0):.2f}")
            st.metric("P/E Ratio", f"{info.get('pe_ratio', 'N/A')}")
        
        with col3:
            st.metric("P/B Ratio", f"{info.get('price_to_book', 'N/A')}")
            st.metric("Dividend Yield", f"{(info.get('dividend_yield', 0)*100):.2f}%" if info.get('dividend_yield') else "N/A")
        
        with col4:
            st.metric("Beta", f"{info.get('beta', 'N/A')}")
            st.metric("Avg Volume", f"{info.get('average_volume', 0):,.0f}")
        
        # Price chart
        st.markdown("### 📈 Price Chart")
        if not data.empty:
            chart = self.chart_generator.create_candlestick_chart(data, f"{info.get('company_name', 'Stock')} Price Chart")
            st.plotly_chart(chart, use_container_width=True)
        
        # Performance summary
        st.markdown("### 🎯 Performance Summary")
        if not data.empty:
            perf_chart = self.chart_generator.create_performance_summary(data, info)
            st.plotly_chart(perf_chart, use_container_width=True)
    
    def _render_technical_tab(self):
        """Render technical analysis tab"""
        if 'technical' not in st.session_state.analysis_results:
            st.info("Technical analysis not available. Please run analysis first.")
            return
        
        technical = st.session_state.analysis_results['technical']
        data = st.session_state.stock_data
        
        # Technical indicators chart
        st.markdown("### 📈 Technical Indicators")
        if not data.empty:
            tech_chart = self.chart_generator.create_technical_indicators_chart(data)
            st.plotly_chart(tech_chart, use_container_width=True)
        
        # Technical summary
        st.markdown("### 📊 Technical Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### 📈 Moving Averages")
            if 'sma_20' in technical:
                current_price = technical['current_price']
                sma_20 = technical.get('sma_20', 0)
                sma_50 = technical.get('sma_50', 0)
                
                if current_price > sma_20:
                    st.success(f"Above SMA 20: ₹{sma_20:.2f}")
                else:
                    st.error(f"Below SMA 20: ₹{sma_20:.2f}")
                
                if current_price > sma_50:
                    st.success(f"Above SMA 50: ₹{sma_50:.2f}")
                else:
                    st.error(f"Below SMA 50: ₹{sma_50:.2f}")
        
        with col2:
            st.markdown("#### 🎯 RSI Analysis")
            rsi = technical.get('rsi', 50)
            rsi_signal = technical.get('rsi_signal', 'Neutral')
            
            if rsi_signal == "Overbought":
                st.warning(f"RSI: {rsi:.1f} - {rsi_signal}")
            elif rsi_signal == "Oversold":
                st.success(f"RSI: {rsi:.1f} - {rsi_signal}")
            else:
                st.info(f"RSI: {rsi:.1f} - {rsi_signal}")
        
        with col3:
            st.markdown("#### 📊 MACD Analysis")
            macd = technical.get('macd', 0)
            macd_signal = technical.get('macd_signal', 0)
            
            if macd > macd_signal:
                st.success("MACD: Bullish Signal")
            else:
                st.error("MACD: Bearish Signal")
            
            st.write(f"MACD: {macd:.4f}")
            st.write(f"Signal: {macd_signal:.4f}")
        
        # Support and resistance
        st.markdown("### 🎯 Support & Resistance")
        support_resistance = self.technical_analyzer.get_support_resistance(data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🔻 Support Levels")
            for level in support_resistance.get('support', []):
                st.write(f"₹{level:.2f}")
        
        with col2:
            st.markdown("#### 🔺 Resistance Levels")
            for level in support_resistance.get('resistance', []):
                st.write(f"₹{level:.2f}")
    
    def _render_patterns_tab(self):
        """Render candlestick patterns tab"""
        if 'patterns' not in st.session_state.analysis_results:
            st.info("Pattern analysis not available. Please run analysis first.")
            return
        
        patterns = st.session_state.analysis_results['patterns']
        pattern_summary = st.session_state.analysis_results.get('pattern_summary', {})
        data = st.session_state.stock_data
        
        # Pattern chart
        st.markdown("### 🕯️ Candlestick Patterns")
        if not data.empty and patterns:
            pattern_chart = self.chart_generator.create_pattern_chart(data, patterns)
            st.plotly_chart(pattern_chart, use_container_width=True)
        
        # Pattern summary
        st.markdown("### 📊 Pattern Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Patterns", pattern_summary.get('total_patterns', 0))
        
        with col2:
            st.metric("Bullish Patterns", pattern_summary.get('bullish_patterns', 0))
        
        with col3:
            st.metric("Bearish Patterns", pattern_summary.get('bearish_patterns', 0))
        
        with col4:
            st.metric("Neutral Patterns", pattern_summary.get('neutral_patterns', 0))
        
        # Recent patterns
        recent_patterns = pattern_summary.get('recent_patterns', {})
        if recent_patterns.get('patterns'):
            st.markdown("### 🔍 Recent Patterns (Last 30 Days)")
            
            for pattern in recent_patterns['patterns'][:10]:  # Show top 10
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                
                with col1:
                    st.write(f"**{pattern['pattern'].replace('_', ' ').title()}**")
                
                with col2:
                    st.write(f"₹{pattern['price']:.2f}")
                
                with col3:
                    if pattern['bullish']:
                        st.success("Bullish")
                    elif pattern['bearish']:
                        st.error("Bearish")
                    else:
                        st.info("Neutral")
                
                with col4:
                    st.write(pattern['strength'])
    
    def _render_ml_tab(self):
        """Render machine learning predictions tab"""
        if 'ml_results' not in st.session_state.analysis_results:
            st.info("ML analysis not available. Please run ML prediction analysis first.")
            return
        
        ml_results = st.session_state.analysis_results['ml_results']
        prediction = st.session_state.analysis_results.get('prediction', {})
        trend = st.session_state.analysis_results.get('trend', {})
        
        # Model performance
        st.markdown("### 🤖 Model Performance")
        
        if isinstance(ml_results, dict) and 'error' not in ml_results:
            col1, col2, col3 = st.columns(3)
            
            for i, (model_name, metrics) in enumerate(ml_results.items()):
                if isinstance(metrics, dict) and 'error' not in metrics:
                    with [col1, col2, col3][i % 3]:
                        st.markdown(f"#### {model_name.replace('_', ' ').title()}")
                        st.metric("R² Score", f"{metrics.get('test_r2', 0):.4f}")
                        st.metric("RMSE", f"{metrics.get('test_rmse', 0):.4f}")
                        st.metric("MAE", f"{metrics.get('test_mae', 0):.4f}")
        
        # Price prediction
        st.markdown("### 🔮 Price Prediction")
        
        if prediction and 'error' not in prediction:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Predicted Price",
                    f"₹{prediction['predicted_price']:.2f}",
                    delta=f"{prediction['change']:+.2f} ({prediction['change_percent']:+.2f}%)"
                )
            
            with col2:
                st.metric("Current Price", f"₹{prediction['current_price']:.2f}")
            
            with col3:
                st.metric("Confidence", prediction['confidence'])
        else:
            st.error(f"Prediction error: {prediction.get('error', 'Unknown error')}")
        
        # Trend prediction
        st.markdown("### 📈 5-Day Trend Prediction")
        
        if trend and 'error' not in trend:
            st.info(f"**Predicted Trend:** {trend['trend']} (Avg: {trend['avg_change_percent']:+.2f}%)")
            
            if trend.get('predictions'):
                trend_df = pd.DataFrame(trend['predictions'])
                st.line_chart(trend_df.set_index('day')['predicted_price'])
                
                st.markdown("#### Daily Predictions")
                for pred in trend['predictions']:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"Day {pred['day']}")
                    with col2:
                        st.write(f"₹{pred['predicted_price']:.2f} ({pred['change_percent']:+.2f}%)")
        else:
            st.error(f"Trend prediction error: {trend.get('error', 'Unknown error')}")
        
        # Feature importance
        feature_importance = self.ml_models.get_feature_importance()
        if feature_importance:
            st.markdown("### 🎯 Feature Importance")
            
            importance_df = pd.DataFrame(
                list(feature_importance.items())[:10],
                columns=['Feature', 'Importance']
            )
            
            st.bar_chart(importance_df.set_index('Feature'))
    
    def _render_data_tab(self):
        """Render detailed data tab"""
        data = st.session_state.stock_data
        
        if data is None or data.empty:
            st.info("No data available")
            return
        
        st.markdown("### 📋 Stock Data")
        
        # Data overview
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Records", len(data))
        
        with col2:
            st.metric("Date Range", f"{data.index[0].strftime('%Y-%m-%d') if hasattr(data.index[0], 'strftime') else 'N/A'}")
        
        with col3:
            st.metric("Last Updated", f"{data.index[-1].strftime('%Y-%m-%d') if hasattr(data.index[-1], 'strftime') else 'N/A'}")
        
        # Data table
        st.markdown("#### Recent Data")
        display_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        
        if 'Date' in data.columns:
            display_data = data[['Date'] + display_columns].tail(20)
        else:
            display_data = data[display_columns].tail(20)
        
        st.dataframe(display_data, use_container_width=True)
        
        # Download data
        st.markdown("#### Download Data")
        csv = data.to_csv()
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"{st.session_state.selected_stock}_data.csv",
            mime="text/csv"
        )
        
        # Data statistics
        st.markdown("#### Data Statistics")
        st.dataframe(data[display_columns].describe(), use_container_width=True)
    
    def run(self):
        """Run the Streamlit dashboard"""
        self.render_header()
        self.render_sidebar()
        self.render_main_content()


# Utility function to run the dashboard
def run_dashboard():
    """Run the stock analysis dashboard"""
    dashboard = StockDashboard()
    dashboard.run()


if __name__ == "__main__":
    run_dashboard()
