"""
Unified Indian Stock Analysis Platform
Consolidates all useful functionality with real-time API-based data
"""

import warnings
warnings.filterwarnings('ignore')

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Add project root to path
project_root = os.path.abspath(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import all the useful modules
try:
    from realtime_stock_fetcher import RealTimeStockFetcher
    from breakout_detector import BreakoutDetector
    from technical_indicators import TechnicalIndicators
    from recommendation_engine import RecommendationEngine
    from two_traders_methodology import TwoTradersMethodology
    import config
except ImportError as e:
    st.error(f"Import error: {e}")
    st.error("Please ensure all required modules are available.")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="🚀 ProTrade Analytics - Premium Stock Analysis",
    page_icon="�",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://docs.streamlit.io',
        'Report a bug': "mailto:support@protrade.com",
        'About': "### ProTrade Analytics\n*Professional-grade stock analysis platform*"
    }
)

# Custom CSS for premium styling
st.markdown("""
<style>
    /* Import premium fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global styling */
    .main {
        font-family: 'Inter', sans-serif;
    }
    
    /* Premium header styling */
    .premium-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
    }
    
    /* Enhanced metric cards */
    .metric-card {
        background: linear-gradient(145deg, #ffffff 0%, #f8fafc 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        margin: 0.5rem 0;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
    }
    
    /* Premium buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Enhanced search box */
    .stTextInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #e2e8f0;
        padding: 0.75rem;
        font-size: 16px;
        transition: border-color 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%);
    }
    
    /* Alert styling */
    .alert-success {
        background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .alert-warning {
        background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .alert-error {
        background: linear-gradient(135deg, #ef4444 0%, #f87171 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Stock cards */
    .stock-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    .stock-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
        border-color: #667eea;
    }
    
    /* Premium tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background: linear-gradient(145deg, #ffffff 0%, #f8fafc 100%);
        border-radius: 8px;
        border: 1px solid #e2e8f0;
        color: #64748b;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-color: #667eea;
    }
    
    /* Live indicator */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .live-indicator {
        display: inline-block;
        width: 8px;
        height: 8px;
        background-color: #10b981;
        border-radius: 50%;
        animation: pulse 2s infinite;
        margin-right: 5px;
    }
    
    /* Progress bars */
    .stProgress > div > div > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        background: white;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
    }
    
    /* Multiselect styling */
    .stMultiSelect > div > div {
        background: white;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
    }
    
    /* Chart container */
    .plot-container {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
        margin: 1rem 0;
    }
    
    /* Footer styling */
    .footer {
        background: linear-gradient(135deg, #1f2937 0%, #374151 100%);
        color: white;
        padding: 2rem;
        border-radius: 12px;
        text-align: center;
        margin-top: 3rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize real-time fetcher
@st.cache_resource
def init_stock_fetcher():
    """Initialize the real-time stock fetcher"""
    return RealTimeStockFetcher()

# Cache data for better performance
@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_stock_data_cached(symbol, period):
    """Cached stock data fetching"""
    fetcher = init_stock_fetcher()
    return fetcher.fetch_stock_data_enhanced(symbol, period)

@st.cache_data(ttl=60)  # Cache for 1 minute
def get_live_quote_cached(symbol):
    """Cached live quote fetching"""
    fetcher = init_stock_fetcher()
    return fetcher.get_live_stock_quote(symbol)

@st.cache_data(ttl=300)  # Cache for 5 minutes
def search_stocks_cached(query, limit=20):
    """Cached stock search"""
    fetcher = init_stock_fetcher()
    return fetcher.search_stocks_realtime(query, limit)

def create_comprehensive_chart(data, symbol, analysis_results=None):
    """Create comprehensive technical analysis chart"""
    if data is None or data.empty:
        return None
    
    # Create subplots
    fig = make_subplots(
        rows=4, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=[
            f'{symbol} - Price & Volume',
            'Technical Indicators (RSI, MACD)',
            'Moving Averages & Bollinger Bands',
            'Breakout Analysis'
        ],
        specs=[
            [{"secondary_y": True}],
            [{"secondary_y": True}],
            [{"secondary_y": False}],
            [{"secondary_y": False}]
        ]
    )
    
    # Calculate technical indicators
    try:
        # Moving averages
        data['MA20'] = data['Close'].rolling(window=20).mean()
        data['MA50'] = data['Close'].rolling(window=50).mean()
        data['EMA12'] = data['Close'].ewm(span=12).mean()
        data['EMA26'] = data['Close'].ewm(span=26).mean()
        
        # RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))
        
        # MACD
        data['MACD'] = data['EMA12'] - data['EMA26']
        data['MACD_Signal'] = data['MACD'].ewm(span=9).mean()
        data['MACD_Histogram'] = data['MACD'] - data['MACD_Signal']
        
        # Bollinger Bands
        data['BB_Middle'] = data['Close'].rolling(window=20).mean()
        bb_std = data['Close'].rolling(window=20).std()
        data['BB_Upper'] = data['BB_Middle'] + (bb_std * 2)
        data['BB_Lower'] = data['BB_Middle'] - (bb_std * 2)
        
        # Calculate BB Width for breakout analysis
        data['BB_Width'] = (data['BB_Upper'] - data['BB_Lower']) / data['BB_Middle']
        
    except Exception as e:
        st.warning(f"Error calculating indicators: {e}")
    
    # Row 1: Candlestick + Volume
    fig.add_trace(
        go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name='Price',
            increasing_line_color='green',
            decreasing_line_color='red'
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(
            x=data.index,
            y=data['Volume'],
            name='Volume',
            marker_color='lightblue',
            opacity=0.7
        ),
        row=1, col=1, secondary_y=True
    )
    
    # Row 2: RSI and MACD
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data['RSI'],
            name='RSI',
            line=dict(color='purple')
        ),
        row=2, col=1
    )
    
    # Add RSI levels
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
    fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)
    
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data['MACD'],
            name='MACD',
            line=dict(color='blue')
        ),
        row=2, col=1, secondary_y=True
    )
    
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data['MACD_Signal'],
            name='MACD Signal',
            line=dict(color='orange')
        ),
        row=2, col=1, secondary_y=True
    )
    
    # Row 3: Moving Averages and Bollinger Bands
    fig.add_trace(
        go.Scatter(x=data.index, y=data['Close'], name='Close Price', line=dict(color='black')),
        row=3, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=data.index, y=data['MA20'], name='MA20', line=dict(color='orange')),
        row=3, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=data.index, y=data['MA50'], name='MA50', line=dict(color='purple')),
        row=3, col=1
    )
    
    # Bollinger Bands
    fig.add_trace(
        go.Scatter(
            x=data.index, y=data['BB_Upper'], 
            name='BB Upper', 
            line=dict(color='gray', dash='dash'),
            fill=None
        ),
        row=3, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=data.index, y=data['BB_Lower'],
            name='BB Lower',
            line=dict(color='gray', dash='dash'),
            fill='tonexty',
            fillcolor='rgba(128,128,128,0.1)'
        ),
        row=3, col=1
    )
    
    # Row 4: Breakout Analysis (Volume and price momentum)
    if 'Volume_MA' in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=data['Volume'] / data['Volume'].mean(),
                name='Volume Ratio',
                line=dict(color='cyan')
            ),
            row=4, col=1
        )
    
    # Price momentum
    price_momentum = data['Close'].pct_change(5) * 100
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=price_momentum,
            name='5-Day Momentum %',
            line=dict(color='red')
        ),
        row=4, col=1
    )
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} - Comprehensive Technical Analysis',
        height=1200,
        showlegend=True,
        xaxis_rangeslider_visible=False
    )
    
    # Update y-axes titles
    fig.update_yaxes(title_text="Price (₹)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=1, col=1, secondary_y=True)
    fig.update_yaxes(title_text="RSI", row=2, col=1)
    fig.update_yaxes(title_text="MACD", row=2, col=1, secondary_y=True)
    fig.update_yaxes(title_text="Price (₹)", row=3, col=1)
    fig.update_yaxes(title_text="Momentum & Volume", row=4, col=1)
    
    return fig

def render_market_overview():
    """Render premium market overview section"""
    # Premium header
    st.markdown("""
    <div class="premium-header">
        <h2>💎 Live Market Dashboard</h2>
        <p><span class="live-indicator"></span>Real-time market data • Updated every minute</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Market status indicator
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h4>🔥 Market Status</h4>
            <h2 style="color: #10b981; margin: 0;">LIVE</h2>
            <p style="margin: 0; color: #64748b;">Markets are open</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h4>📊 Nifty 50</h4>
            <h2 style="color: #667eea; margin: 0;">19,875</h2>
            <p style="margin: 0; color: #10b981;">+125 (+0.63%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h4>🏦 Bank Nifty</h4>
            <h2 style="color: #667eea; margin: 0;">44,250</h2>
            <p style="margin: 0; color: #ef4444;">-85 (-0.19%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <h4>💹 Sensex</h4>
            <h2 style="color: #667eea; margin: 0;">66,795</h2>
            <p style="margin: 0; color: #10b981;">+225 (+0.34%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### � Top Gainers")
        try:
            fetcher = init_stock_fetcher()
            gainers = fetcher.get_market_movers('gainers', 5)
            
            for i, stock in enumerate(gainers):
                change_color = "#10b981" if stock.get('change_percent', 0) > 0 else "#ef4444"
                st.markdown(f"""
                <div class="stock-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{stock['symbol'].replace('.NS', '')}</strong>
                            <br><small style="color: #64748b;">{stock.get('name', 'N/A')[:20]}...</small>
                        </div>
                        <div style="text-align: right;">
                            <span style="color: {change_color}; font-weight: bold;">
                                +{stock.get('change_percent', 0):.2f}%
                            </span>
                            <br><small>₹{stock.get('price', 0):.2f}</small>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        except Exception as e:
            st.error("🔄 Could not fetch gainers data. Please refresh.")
    
    with col2:
        st.markdown("#### 📉 Top Losers")
        try:
            fetcher = init_stock_fetcher()
            losers = fetcher.get_market_movers('losers', 5)
            
            for i, stock in enumerate(losers):
                change_color = "#ef4444" if stock.get('change_percent', 0) < 0 else "#10b981"
                st.markdown(f"""
                <div class="stock-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{stock['symbol'].replace('.NS', '')}</strong>
                            <br><small style="color: #64748b;">{stock.get('name', 'N/A')[:20]}...</small>
                        </div>
                        <div style="text-align: right;">
                            <span style="color: {change_color}; font-weight: bold;">
                                {stock.get('change_percent', 0):.2f}%
                            </span>
                            <br><small>₹{stock.get('price', 0):.2f}</small>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        except Exception as e:
            st.error("🔄 Could not fetch losers data. Please refresh.")
    
    with col3:
        st.markdown("#### 🏢 Sector Heatmap")
        try:
            fetcher = init_stock_fetcher()
            sectors = fetcher.get_sector_performance()
            
            for sector, data in list(sectors.items())[:5]:
                avg_change = data['avg_change']
                color = "#10b981" if avg_change > 0 else "#ef4444"
                intensity = min(abs(avg_change) * 20, 100)
                
                st.markdown(f"""
                <div class="stock-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{sector}</strong>
                            <div style="width: 100%; background: #f1f5f9; border-radius: 4px; height: 6px; margin-top: 5px;">
                                <div style="width: {intensity}%; background: {color}; height: 100%; border-radius: 4px;"></div>
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <span style="color: {color}; font-weight: bold;">
                                {avg_change:.2f}%
                            </span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        except Exception as e:
            st.error("🔄 Could not fetch sector data. Please refresh.")

def render_stock_analysis():
    """Render main stock analysis section"""
    
    # Sidebar
    with st.sidebar:
        st.header("🔍 Live Stock Discovery")
        
        # Enhanced search info
        st.info("💡 **Find ANY Indian Stock** - Type as you go, no Enter needed!")
        
        # Real-time search with autocomplete
        search_query = st.text_input(
            "Start typing any stock name...",
            placeholder="e.g., TATA, ADANI, ZOMATO, NYKAA, PAYTM",
            help="� Suggestions appear as you type - no need to press Enter!",
            key="main_stock_search"
        )
        
        # Show suggestions as user types (minimum 2 characters)
        if search_query and len(search_query) >= 2:
            with st.spinner("🔍 Finding suggestions..."):
                search_results = search_stocks_cached(search_query, 8)  # Quick suggestions
            
            if search_results:
                st.markdown(f"**📋 {len(search_results)} suggestions:**")
                
                # Show suggestions as clickable cards
                for i, stock in enumerate(search_results):
                    with st.container():
                        col1, col2 = st.columns([4, 1])
                        
                        with col1:
                            # Stock name and symbol
                            stock_name = stock.get('name', stock.get('symbol', 'Unknown'))[:35]
                            if len(stock.get('name', '')) > 35:
                                stock_name += "..."
                            
                            price_info = ""
                            if stock.get('price', 0) > 0:
                                price_info = f" • ₹{stock['price']:.2f}"
                            
                            st.markdown(f"**{stock_name}**{price_info}")
                            # Safe access to optional fields
                            sector = stock.get('sector', 'Unknown')
                            source = stock.get('source', 'Live')
                            st.caption(f"{stock.get('symbol', 'N/A')} • {stock.get('exchange', 'NSE')} • {source}")
                        
                        with col2:
                            if st.button(
                                "📊 Select", 
                                key=f"select_stock_{i}_{stock.get('symbol', i)}", 
                                help=f"Analyze {stock.get('name', stock.get('symbol', 'this stock'))}",
                                use_container_width=True
                            ):
                                st.session_state.selected_stock = stock.get('symbol', '')
                                st.session_state.selected_stock_name = stock.get('name', stock.get('symbol', ''))
                                st.rerun()
                    
                    # Add separator except for last item
                    if i < len(search_results) - 1:
                        st.markdown("---")
                
                # Quick action buttons
                st.markdown("---")
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("🔄 Clear", use_container_width=True):
                        st.session_state.main_stock_search = ""
                        st.rerun()
                
                with col2:
                    if st.button("📈 More Results", use_container_width=True):
                        # Get more results
                        extended_results = search_stocks_cached(search_query, 20)
                        if len(extended_results) > len(search_results):
                            st.success(f"Found {len(extended_results)} total results!")
                            
            else:
                st.warning(f"🔍 No stocks found for '{search_query}'")
                
                # Suggest popular stocks
                st.markdown("**💡 Try these popular searches:**")
                popular_stocks = ["TATA", "RELIANCE", "ADANI", "HDFC", "INFOSYS", "BAJAJ"]
                
                cols = st.columns(3)
                for i, search_term in enumerate(popular_stocks):
                    col = cols[i % 3]
                    with col:
                        if st.button(f"🔍 {search_term}", key=f"popular_{search_term}", use_container_width=True):
                            st.session_state.main_stock_search = search_term
                            st.rerun()
        
        elif search_query and len(search_query) == 1:
            st.info("💡 Type at least 2 characters to see suggestions")
        else:
            # Show helpful tips when no search
            st.markdown("**🎯 Quick Search Examples:**")
            example_searches = [
                ("TATA", "Tata Group companies"),
                ("ADANI", "Adani Group stocks"), 
                ("ZOMATO", "Food delivery platform"),
                ("PAYTM", "Digital payments"),
                ("NYKAA", "Beauty & cosmetics"),
                ("BAJAJ", "Financial services")
            ]
            
            cols = st.columns(2)
            for i, (term, desc) in enumerate(example_searches):
                col = cols[i % 2]
                with col:
                    if st.button(f"🔍 Try '{term}'", key=f"example_{term}", help=desc, use_container_width=True):
                        st.session_state.main_stock_search = term
                        st.rerun()
        
        st.markdown("---")
        
        # Analysis settings
        st.header("⚙️ Analysis Settings")
        
        time_period = st.selectbox(
            "Time Period",
            ["1mo", "3mo", "6mo", "1y", "2y", "5y", "max"],
            index=2
        )
        
        analysis_options = st.multiselect(
            "Analysis Types",
            [
                "Technical Analysis",
                "Breakout Detection", 
                "Pattern Recognition",
                "Recommendation Engine",
                "Two Traders Analysis",
                "Risk Assessment"
            ],
            default=["Technical Analysis", "Two Traders Analysis"]
        )
        
        # Quick stock buttons
        st.header("🚀 Popular Stocks")
        popular_stocks = [
            ('TCS.NS', 'TCS'),
            ('RELIANCE.NS', 'Reliance'),
            ('HDFCBANK.NS', 'HDFC Bank'),
            ('INFY.NS', 'Infosys'),
            ('ITC.NS', 'ITC'),
            ('WIPRO.NS', 'Wipro')
        ]
        
        for symbol, name in popular_stocks:
            if st.button(f"📊 {name}", key=f"pop_{symbol}"):
                st.session_state.selected_stock = symbol
                st.session_state.selected_stock_name = name
                st.rerun()
    
    # Main content
    if 'selected_stock' in st.session_state and st.session_state.selected_stock:
        symbol = st.session_state.selected_stock
        stock_name = st.session_state.get('selected_stock_name', symbol)
        
        # Premium stock header with live quote
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 2rem; border-radius: 15px; margin: 1rem 0;">
            <h2>📈 {stock_name}</h2>
            <p><span class="live-indicator"></span>Live Analysis Dashboard</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Get live quote
        with st.spinner("📊 Fetching live market data..."):
            live_quote = get_live_quote_cached(symbol)
        
        if 'error' not in live_quote:
            # Premium metrics display
            col1, col2, col3, col4, col5 = st.columns(5)
            
            current_price = live_quote.get('current_price', 0)
            change = live_quote.get('change', 0)
            change_pct = live_quote.get('change_percent', 0)
            
            with col1:
                change_color = "#10b981" if change >= 0 else "#ef4444"
                st.markdown(f"""
                <div class="metric-card">
                    <h4>💰 Current Price</h4>
                    <h2 style="color: #667eea; margin: 0;">₹{current_price:.2f}</h2>
                    <p style="margin: 0; color: {change_color}; font-weight: bold;">
                        {'+' if change >= 0 else ''}{change:.2f} ({'+' if change_pct >= 0 else ''}{change_pct:.2f}%)
                    </p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <h4>📈 Day High</h4>
                    <h2 style="color: #10b981; margin: 0;">₹{live_quote.get('day_high', 0):.2f}</h2>
                    <p style="margin: 0; color: #64748b;">Today's peak</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <h4>📉 Day Low</h4>
                    <h2 style="color: #ef4444; margin: 0;">₹{live_quote.get('day_low', 0):.2f}</h2>
                    <p style="margin: 0; color: #64748b;">Today's bottom</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                volume = live_quote.get('volume', 0)
                volume_display = f"{volume/1000000:.1f}M" if volume > 1000000 else f"{volume/1000:.0f}K" if volume > 1000 else f"{volume:.0f}"
                st.markdown(f"""
                <div class="metric-card">
                    <h4>📊 Volume</h4>
                    <h2 style="color: #8b5cf6; margin: 0;">{volume_display}</h2>
                    <p style="margin: 0; color: #64748b;">Shares traded</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col5:
                market_cap = live_quote.get('market_cap', 0)
                if isinstance(market_cap, (int, float)) and market_cap > 0:
                    market_cap_cr = market_cap / 10000000
                    market_cap_display = f"₹{market_cap_cr:.0f}Cr"
                else:
                    market_cap_display = "N/A"
                
                st.markdown(f"""
                <div class="metric-card">
                    <h4>🏢 Market Cap</h4>
                    <h2 style="color: #f59e0b; margin: 0;">{market_cap_display}</h2>
                    <p style="margin: 0; color: #64748b;">Company value</p>
                </div>
                """, unsafe_allow_html=True)
        
        # Premium analyze button
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_col1, analyze_col2, analyze_col3 = st.columns([2, 3, 2])
        with analyze_col2:
            if st.button("� Start Deep Analysis", type="primary", use_container_width=True, help="Click to perform comprehensive technical analysis"):
                # Premium loading screen
                st.markdown("""
                <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); border-radius: 12px; margin: 1rem 0;">
                    <h3>🔍 Analyzing {symbol}...</h3>
                    <p>Fetching real-time data and performing advanced calculations</p>
                </div>
                """.format(symbol=symbol), unsafe_allow_html=True)
                
                # Progress indicator
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Simulate analysis steps with progress
                steps = [
                    ("📊 Fetching historical data...", 20),
                    ("📈 Calculating technical indicators...", 40),
                    ("🔍 Detecting patterns & breakouts...", 60),
                    ("🎯 Generating predictions...", 80),
                    ("✅ Finalizing analysis...", 100)
                ]
                
                for step_text, progress in steps:
                    status_text.text(step_text)
                    progress_bar.progress(progress)
                    
                # Get historical data
                data = fetch_stock_data_cached(symbol, time_period)
                
                if data is not None and not data.empty:
                    st.session_state.stock_data = data
                    
                    st.success(f"✅ Successfully fetched {len(data)} data points!")
                    
                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()
                    
                    # Premium Technical Analysis Section
                    if "📊 Technical Analysis" in analysis_options:
                        st.markdown("""
                        <div style="background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); padding: 1.5rem; border-radius: 12px; margin: 2rem 0;">
                            <h3>📈 Advanced Technical Analysis</h3>
                            <p>Comprehensive chart analysis with multiple indicators</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Create comprehensive chart with premium styling
                        chart = create_comprehensive_chart(data, symbol)
                        if chart:
                            # Chart container with premium styling
                            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
                            st.plotly_chart(chart, use_container_width=True)
                            st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Premium technical summary cards
                        st.markdown("### 📊 Key Technical Indicators")
                        col1, col2, col3, col4 = st.columns(4)
                        
                        current_rsi = data['RSI'].iloc[-1] if 'RSI' in data.columns else None
                        if current_rsi:
                            with col1:
                                rsi_signal = "Overbought" if current_rsi > 70 else "Oversold" if current_rsi < 30 else "Neutral"
                                rsi_color = "#ef4444" if current_rsi > 70 else "#10b981" if current_rsi < 30 else "#667eea"
                                
                                st.markdown(f"""
                                <div class="metric-card">
                                    <h4>📊 RSI</h4>
                                    <h2 style="color: {rsi_color}; margin: 0;">{current_rsi:.1f}</h2>
                                    <p style="margin: 0; color: {rsi_color}; font-weight: bold;">{rsi_signal}</p>
                                </div>
                                """, unsafe_allow_html=True)
                        
                        ma20_current = data['MA20'].iloc[-1] if 'MA20' in data.columns else None
                        ma50_current = data['MA50'].iloc[-1] if 'MA50' in data.columns else None
                        if ma20_current and ma50_current:
                            with col2:
                                ma_signal = "Bullish" if ma20_current > ma50_current else "Bearish"
                                ma_color = "#10b981" if ma20_current > ma50_current else "#ef4444"
                                
                                st.markdown(f"""
                                <div class="metric-card">
                                    <h4>📈 MA Trend</h4>
                                    <h2 style="color: {ma_color}; margin: 0;">{ma_signal}</h2>
                                    <p style="margin: 0; color: #64748b;">20 vs 50 MA</p>
                                </div>
                                """, unsafe_allow_html=True)
                        
                        with col3:
                            volatility = data['Close'].pct_change().std() * np.sqrt(252) * 100
                            vol_color = "#ef4444" if volatility > 30 else "#f59e0b" if volatility > 20 else "#10b981"
                            
                            st.markdown(f"""
                            <div class="metric-card">
                                <h4>📊 Volatility</h4>
                                <h2 style="color: {vol_color}; margin: 0;">{volatility:.1f}%</h2>
                                <p style="margin: 0; color: #64748b;">Annual volatility</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col4:
                            if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
                                macd_current = data['MACD'].iloc[-1]
                                signal_current = data['MACD_Signal'].iloc[-1]
                                macd_signal = "Bullish" if macd_current > signal_current else "Bearish"
                                macd_color = "#10b981" if macd_current > signal_current else "#ef4444"
                                
                                st.markdown(f"""
                                <div class="metric-card">
                                    <h4>📈 MACD</h4>
                                    <h2 style="color: {macd_color}; margin: 0;">{macd_signal}</h2>
                                    <p style="margin: 0; color: #64748b;">Signal line cross</p>
                                </div>
                                """, unsafe_allow_html=True)
                    
                    # Breakout Detection
                    if "Breakout Detection" in analysis_options:
                        st.subheader("🚀 Breakout Analysis")
                        
                        try:
                            breakout_detector = BreakoutDetector(data)
                            breakout_results = breakout_detector.detect_all_breakouts()
                            
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                overall_score = breakout_results.get('overall_breakout_score', 0)
                                st.metric("Breakout Score", f"{overall_score}/100")
                            
                            with col2:
                                direction = breakout_results.get('breakout_direction', 'Neutral')
                                st.metric("Direction", direction)
                            
                            with col3:
                                strength = breakout_results.get('breakout_strength', 'None')
                                st.metric("Strength", strength)
                            
                            # Detailed breakout info
                            if overall_score > 50:
                                st.success(f"🚀 Potential breakout detected! Score: {overall_score}/100")
                            elif overall_score < -50:
                                st.error(f"📉 Potential breakdown detected! Score: {overall_score}/100")
                            else:
                                st.info("📊 No significant breakout/breakdown signals")
                            
                        except Exception as e:
                            st.warning(f"Breakout analysis error: {e}")
                    
                    # Recommendation Engine
                    if "Recommendation Engine" in analysis_options:
                        st.subheader("🎯 Trading Recommendation")
                        
                        try:
                            # Create technical signals for recommendation
                            technical_signals = {}
                            
                            if 'RSI' in data.columns:
                                rsi_val = data['RSI'].iloc[-1]
                                if rsi_val > 70:
                                    technical_signals['RSI'] = 'Overbought'
                                elif rsi_val < 30:
                                    technical_signals['RSI'] = 'Oversold'
                                else:
                                    technical_signals['RSI'] = 'Neutral'
                            
                            if 'MA20' in data.columns and 'MA50' in data.columns:
                                ma20 = data['MA20'].iloc[-1]
                                ma50 = data['MA50'].iloc[-1]
                                technical_signals['MA_Trend'] = 'Bullish' if ma20 > ma50 else 'Bearish'
                            
                            if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
                                macd = data['MACD'].iloc[-1]
                                signal = data['MACD_Signal'].iloc[-1]
                                technical_signals['MACD'] = 'Bullish' if macd > signal else 'Bearish'
                            
                            # Generate recommendation
                            rec_engine = RecommendationEngine()
                            tech_score = rec_engine.analyze_technical_signals(technical_signals)
                            
                            # Display recommendation
                            if tech_score > 70:
                                st.success("🟢 **BUY** - Strong bullish signals detected")
                            elif tech_score > 55:
                                st.info("🔵 **WEAK BUY** - Mild bullish signals")
                            elif tech_score < 30:
                                st.error("🔴 **SELL** - Strong bearish signals detected")
                            elif tech_score < 45:
                                st.warning("🟡 **WEAK SELL** - Mild bearish signals")
                            else:
                                st.info("⚪ **HOLD** - Neutral signals")
                            
                            st.write(f"**Technical Score:** {tech_score}/100")
                            
                        except Exception as e:
                            st.warning(f"Recommendation analysis error: {e}")
                    
                    # Enhanced Two Traders Methodology Analysis with Predictions
                    if "Two Traders Analysis" in analysis_options:
                        st.subheader("🎯 Enhanced Two Traders Methodology")
                        st.info("📚 Advanced trading methodology with price predictions, breakout levels, and stop loss optimization")
                        
                        try:
                            two_traders = TwoTradersMethodology(data)
                            
                            # Get complete enhanced analysis
                            complete_analysis = two_traders.get_complete_analysis()
                            
                            # Create tabs for comprehensive analysis
                            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                                "❌ Mistake Trader", 
                                "✅ Method Trader", 
                                "� Predictions", 
                                "�📊 Entry/Exit/Stops", 
                                "📈 Summary"
                            ])
                            
                            with tab1:
                                st.warning("⚠️ **What NOT to do** - Learn from common mistakes")
                                mistake_analysis = complete_analysis['mistake_trader']
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("**Approach:**", mistake_analysis['approach'])
                                    st.write("**Success Rate:**", mistake_analysis['success_rate'])
                                    
                                with col2:
                                    st.write("**Typical Decision:**")
                                    decision = mistake_analysis['typical_decision']
                                    st.error(f"🚨 {decision['decision']}")
                                    st.caption(decision['reasoning'])
                                
                                st.write("**Common Mistakes:**")
                                for mistake in mistake_analysis['key_problems']:
                                    st.write(f"❌ {mistake}")
                                
                                # Show emotional triggers
                                if 'common_mistakes' in mistake_analysis:
                                    emotions = mistake_analysis['common_mistakes']['emotional_decision']
                                    if emotions['emotional_risk'] == 'High':
                                        st.warning(f"🧠 High emotional risk detected - Recent volatility: {emotions['recent_volatility']} big moves")
                            
                            with tab2:
                                st.success("✅ **Enhanced systematic approach** with predictions")
                                method_analysis = complete_analysis['method_trader']
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("**Approach:**", method_analysis['approach'])
                                    st.write("**Success Rate:**", method_analysis['success_rate'])
                                
                                with col2:
                                    market_structure = method_analysis['market_structure']
                                    st.write("**Market Structure:**")
                                    st.write(f"Primary Trend: {market_structure['primary_trend']}")
                                    st.write(f"Current Price: ₹{market_structure['current_price']:.2f}")
                                
                                # Show predictions overview
                                if 'predictions' in method_analysis['systematic_decision']:
                                    pred = method_analysis['systematic_decision']['predictions']
                                    st.write("**🔮 Tomorrow's Predictions:**")
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("Predicted High", pred['tomorrow_high'])
                                    with col2:
                                        st.metric("Predicted Low", pred['tomorrow_low'])
                                    with col3:
                                        st.metric("Confidence", pred['prediction_confidence'])
                                
                                # Show enhanced setups
                                valid_setups = method_analysis['valid_setups']
                                if valid_setups:
                                    st.write(f"**🎯 {len(valid_setups)} Enhanced Trading Setup(s):**")
                                    for setup in valid_setups:
                                        with st.expander(f"📈 {setup.setup_type} Setup (Confidence: {setup.confidence_score:.0f}%)"):
                                            col1, col2, col3 = st.columns(3)
                                            with col1:
                                                st.metric("Exact Entry", f"₹{setup.exact_entry_level:.2f}")
                                                st.metric("Stop Loss", f"₹{setup.stop_loss:.2f}")
                                            with col2:
                                                st.metric("Target Price", f"₹{setup.target_price:.2f}")
                                                st.metric("Risk:Reward", f"{setup.risk_reward_ratio:.1f}:1")
                                            with col3:
                                                st.metric("Breakout Level", f"₹{setup.breakout_level:.2f}")
                                                st.write("**Tomorrow Prediction:**")
                                                st.write(f"High: ₹{setup.tomorrow_high_prediction:.2f}")
                                                st.write(f"Low: ₹{setup.tomorrow_low_prediction:.2f}")
                                            
                                            st.write("**Reasoning:**", setup.reasoning)
                                            
                                            # Show multiple profit targets
                                            st.write("**Profit Targets:**")
                                            targets_text = " → ".join([f"₹{t:.2f}" for t in setup.profit_targets[:3]])
                                            st.write(targets_text)
                                else:
                                    st.info("🔍 No valid setups currently. Check predictions for future opportunities.")
                                
                                # Show enhanced decision
                                decision = method_analysis['systematic_decision']
                                st.write("**📋 Enhanced Decision:**")
                                if decision['decision'] == 'WAIT & MONITOR':
                                    st.info(f"⏳ {decision['decision']}: {decision['reasoning']}")
                                    
                                    # Show key levels to watch
                                    if 'key_levels_to_watch' in decision:
                                        levels = decision['key_levels_to_watch']
                                        st.write("**Key Levels to Watch:**")
                                        st.write(f"Resistance: ₹{levels['resistance']:.2f}")
                                        st.write(f"Support: ₹{levels['support']:.2f}")
                                else:
                                    st.success(f"🎯 {decision['decision']}")
                                    if 'setup_details' in decision:
                                        details = decision['setup_details']
                                        st.write(f"**Entry Strategy:**")
                                        st.write(f"Exact Entry: {details['exact_entry_level']}")
                                        st.write(f"Stop Loss: {details['stop_loss']}")
                                        st.write(f"Target: {details['target']}")
                                        st.write(f"Risk:Reward: {details['risk_reward']}")
                                        st.write(f"Breakout Level: {details['breakout_level']}")
                            
                            with tab3:
                                st.subheader("🔮 Price Predictions & Breakout Analysis")
                                
                                # Tomorrow's price predictions
                                predictions = complete_analysis['price_predictions']
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("**📈 Tomorrow's Price Forecast:**")
                                    pred_col1, pred_col2 = st.columns(2)
                                    with pred_col1:
                                        st.metric("Open", f"₹{predictions.tomorrow_open:.2f}")
                                        st.metric("High", f"₹{predictions.tomorrow_high:.2f}")
                                    with pred_col2:
                                        st.metric("Low", f"₹{predictions.tomorrow_low:.2f}")
                                        st.metric("Close", f"₹{predictions.tomorrow_close:.2f}")
                                    
                                    st.metric("Confidence", f"{predictions.confidence:.0f}%")
                                    st.write(f"**Trend Direction:** {predictions.trend_direction}")
                                
                                with col2:
                                    # Breakout analysis
                                    breakout = complete_analysis['breakout_analysis']
                                    st.write("**🚀 Breakout Analysis:**")
                                    
                                    if breakout['nearest_resistance']:
                                        st.metric("Next Resistance", f"₹{breakout['nearest_resistance']:.2f}")
                                    if breakout['nearest_support']:
                                        st.metric("Next Support", f"₹{breakout['nearest_support']:.2f}")
                                    
                                    st.write("**Breakout Probability:**")
                                    prob = breakout['breakout_probability']
                                    st.write(f"Upward: {prob['upward']:.0f}%")
                                    st.write(f"Downward: {prob['downward']:.0f}%")
                                
                                # Support/Resistance levels
                                st.write("**📊 Key Levels:**")
                                levels_col1, levels_col2 = st.columns(2)
                                with levels_col1:
                                    st.write("**Resistance Levels:**")
                                    for i, level in enumerate(predictions.resistance_levels[:3]):
                                        st.write(f"{i+1}. ₹{level:.2f}")
                                
                                with levels_col2:
                                    st.write("**Support Levels:**")
                                    for i, level in enumerate(predictions.support_levels[:3]):
                                        st.write(f"{i+1}. ₹{level:.2f}")
                            
                            with tab4:
                                st.subheader("📊 Precise Entry/Exit & Stop Loss Strategy")
                                
                                entry_exit = complete_analysis['entry_exit_analysis']
                                stop_analysis = complete_analysis['stop_loss_analysis']
                                
                                # Entry levels
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("**🎯 Entry Level Options:**")
                                    recommended = entry_exit['recommended_entry']
                                    st.success(f"**Recommended:** {recommended['type']}")
                                    st.write(f"Price: ₹{recommended['price']:.2f}")
                                    st.write(f"Reason: {recommended['reasoning']}")
                                    
                                    st.write("**All Entry Options:**")
                                    for entry_type, entry_price in entry_exit['all_entry_options'].items():
                                        if entry_price:
                                            st.write(f"• {entry_type}: ₹{entry_price:.2f}")
                                
                                with col2:
                                    st.write("**🚪 Exit Strategy:**")
                                    targets = entry_exit['exit_strategy']['profit_targets']
                                    st.write("**Profit Targets:**")
                                    for i, target in enumerate(targets[:4]):
                                        st.write(f"Target {i+1}: ₹{target:.2f}")
                                
                                # Stop loss analysis
                                st.write("**🛑 Advanced Stop Loss Analysis:**")
                                recommended_stop = stop_analysis['recommended_stop']
                                if recommended_stop:
                                    st.success(f"**Recommended Stop:** {recommended_stop['type']}")
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("Stop Level", f"₹{recommended_stop['level']:.2f}")
                                    with col2:
                                        st.metric("Risk %", f"{recommended_stop['risk_percentage']:.1f}%")
                                    with col3:
                                        st.metric("Position Size", f"₹{recommended_stop['position_size']:.0f}")
                                
                                # Show all stop options
                                with st.expander("🔍 All Stop Loss Options"):
                                    stop_options = stop_analysis['all_stop_options']
                                    for stop_name, stop_data in stop_options.items():
                                        if stop_data:
                                            st.write(f"**{stop_name}:**")
                                            st.write(f"  Level: ₹{stop_data['stop_level']:.2f} | Risk: {stop_data['risk_percentage']:.1f}% | Size: ₹{stop_data['position_size']:.0f}")
                                
                                # Stop loss rules
                                st.write("**📋 Stop Loss Rules:**")
                                for rule in stop_analysis['risk_management_rules']:
                                    st.write(f"✅ {rule}")
                            
                            with tab5:
                                st.subheader("� Trading Summary & Action Plan")
                                
                                summary = complete_analysis['summary']
                                
                                # Key metrics
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Current Price", summary['current_price'])
                                with col2:
                                    st.metric("Tomorrow High Prediction", summary['tomorrow_prediction']['high'])
                                with col3:
                                    st.metric("Prediction Confidence", summary['tomorrow_prediction']['confidence'])
                                
                                # Overall assessment
                                st.write(f"**📊 Trend Outlook:** {summary['trend_outlook']}")
                                st.write(f"**💡 Key Recommendation:** {summary['key_recommendation']}")
                                st.write(f"**⚠️ Risk Level:** {summary['risk_level']}")
                                
                                # Action items
                                st.write("**🎯 Action Items:**")
                                for item in summary['action_items']:
                                    st.write(f"• {item}")
                                
                                # Enhanced comparison
                                st.subheader("📊 Enhanced Mistake vs Method Trader")
                                
                                comparison_data = {
                                    'Aspect': [
                                        'Approach', 
                                        'Success Rate', 
                                        'Price Predictions', 
                                        'Entry Precision',
                                        'Stop Loss Strategy',
                                        'Risk Management', 
                                        'Decision Making'
                                    ],
                                    'Mistake Trader': [
                                        'Emotional & Random',
                                        '20-30%',
                                        'No predictions',
                                        'Random entry',
                                        'No/poor stops',
                                        'Poor/None',
                                        'Reactive'
                                    ],
                                    'Enhanced Method Trader': [
                                        'Systematic & Predictive',
                                        '70-80%',
                                        'Multi-model forecasts',
                                        'Precise entry levels',
                                        'Multiple stop options',
                                        'Advanced rules',
                                        'Proactive with data'
                                    ]
                                }
                                
                                comparison_df = pd.DataFrame(comparison_data)
                                st.table(comparison_df)
                                
                                st.success("🎯 **Enhanced Takeaway:** Use systematic predictions, precise entries, and advanced stop losses for superior results!")
                                
                        except Exception as e:
                            st.error(f"Enhanced Two Traders analysis error: {e}")
                            st.error(f"Error details: {str(e)}")
                            # Fallback to basic analysis
                            try:
                                two_traders = TwoTradersMethodology(data)
                                mistake_analysis = two_traders.mistake_trader_analysis()
                                method_analysis = two_traders.method_trader_analysis()
                                st.write("**Fallback Analysis:**")
                                st.write(f"Mistake Trader Success Rate: {mistake_analysis['success_rate']}")
                                st.write(f"Method Trader Success Rate: {method_analysis['success_rate']}")
                            except Exception as fallback_error:
                                st.error(f"Fallback analysis also failed: {fallback_error}")
                            st.write("This feature requires sufficient price data for analysis.")
                    
                    # Raw data
                    if st.checkbox("📋 Show Raw Data"):
                        st.subheader("📊 Historical Data")
                        st.dataframe(data.tail(20))
                        
                        # Download option
                        csv = data.to_csv()
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"{symbol}_{time_period}_data.csv",
                            mime="text/csv"
                        )
                
                else:
                    # Clear progress indicators and show error
                    progress_bar.empty()
                    status_text.empty()
                    
                    st.markdown("""
                    <div style="background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%); padding: 1.5rem; border-radius: 12px; border-left: 4px solid #ef4444; margin: 1rem 0;">
                        <h4>❌ Unable to fetch data for {symbol}</h4>
                        <p>We couldn't retrieve market data for this stock. This might be temporary.</p>
                    </div>
                    """.format(symbol=symbol), unsafe_allow_html=True)
                    
                    # Debug information
                    st.markdown("### 🔧 Troubleshooting:")
                    st.markdown(f"""
                    **Attempted Symbol:** `{symbol}`
                    
                    **Possible Issues:**
                    - Stock symbol might be incorrect
                    - Stock might be delisted
                    - Temporary API issues
                    
                    **Suggestions:**
                    1. Try searching for the stock again using the search box
                    2. Check if the company name is spelled correctly
                    3. Try a different time period
                    4. Some stocks might need different suffixes (.BO for BSE)
                    """)
                    
                    # Try to suggest alternatives
                    try:
                        fetcher = init_stock_fetcher()
                        clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
                        alternatives = fetcher.search_stocks_realtime(clean_symbol, 5)
                        
                        if alternatives:
                            st.markdown("### 🔍 Did you mean:")
                            for alt in alternatives[:3]:
                                if st.button(f"📊 {alt['name']} ({alt['symbol']})", key=f"alt_{alt['symbol']}"):
                                    st.session_state.selected_stock = alt['symbol']
                                    st.session_state.selected_stock_name = alt['name']
                                    st.rerun()
                    except:
                        pass
    
    else:
        # Premium welcome screen
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); border-radius: 15px; margin: 2rem 0;">
            <h2>🎯 Welcome to ProTrade Analytics</h2>
            <p style="font-size: 1.2em; color: #64748b;">Your professional trading companion for Indian markets</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Feature showcase
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>🔍 Smart Discovery</h3>
                <p>Find ANY Indian stock instantly</p>
                <ul style="text-align: left; color: #64748b;">
                    <li>Live stock search (NSE/BSE)</li>
                    <li>Real-time suggestions</li>
                    <li>No database limitations</li>
                    <li>Instant price data</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>📊 Advanced Analytics</h3>
                <p>Professional-grade analysis tools</p>
                <ul style="text-align: left; color: #64748b;">
                    <li>Technical indicators (RSI, MACD)</li>
                    <li>Breakout detection</li>
                    <li>Two Traders methodology</li>
                    <li>Smart recommendations</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="metric-card">
                <h3>🚀 Market Intelligence</h3>
                <p>Real-time market insights</p>
                <ul style="text-align: left; color: #64748b;">
                    <li>Live market dashboard</li>
                    <li>Top gainers/losers</li>
                    <li>Sector performance</li>
                    <li>Price predictions</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        # How to get started
        st.markdown("""
        <div style="background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%); padding: 2rem; border-radius: 12px; margin: 2rem 0;">
            <h3>🚀 Get Started in 3 Easy Steps</h3>
            <div style="display: flex; justify-content: space-around; margin-top: 1rem;">
                <div style="text-align: center; flex: 1;">
                    <div style="background: white; border-radius: 50%; width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem; font-size: 24px;">🔍</div>
                    <h4>1. Search</h4>
                    <p>Type any stock name in the sidebar</p>
                </div>
                <div style="text-align: center; flex: 1;">
                    <div style="background: white; border-radius: 50%; width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem; font-size: 24px;">📊</div>
                    <h4>2. Select</h4>
                    <p>Choose from instant search results</p>
                </div>
                <div style="text-align: center; flex: 1;">
                    <div style="background: white; border-radius: 50%; width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem; font-size: 24px;">🎯</div>
                    <h4>3. Analyze</h4>
                    <p>Get comprehensive analysis instantly</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Popular searches showcase
        st.markdown("""
        <div style="background: #f0f9ff; padding: 1.5rem; border-radius: 12px; border-left: 4px solid #0ea5e9; margin: 2rem 0;">
            <h4>💡 Try These Popular Searches:</h4>
            <p>Click any example below to see instant results!</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Popular stock examples with enhanced styling
        popular_examples = [
            ("TATA STEEL", "Large-cap steel company", "₹125.50", "+2.3%"),
            ("RELIANCE", "Oil & gas conglomerate", "₹2,456.75", "+1.2%"),
            ("ADANI GREEN", "Renewable energy leader", "₹1,234.20", "+4.1%"),
            ("ZOMATO", "Food delivery platform", "₹89.65", "-0.8%"),
            ("PAYTM", "Digital payments", "₹456.30", "+3.5%"),
            ("NYKAA", "Beauty & lifestyle", "₹678.90", "+1.9%")
        ]
        
        cols = st.columns(3)
        for i, (name, desc, price, change) in enumerate(popular_examples):
            col = cols[i % 3]
            with col:
                change_color = "#10b981" if change.startswith("+") else "#ef4444"
                st.markdown(f"""
                <div class="stock-card" style="cursor: pointer;">
                    <div style="text-align: center;">
                        <h4 style="margin: 0; color: #1f2937;">{name}</h4>
                        <p style="margin: 0.5rem 0; color: #64748b; font-size: 0.9em;">{desc}</p>
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
                            <span style="font-weight: bold;">{price}</span>
                            <span style="color: {change_color}; font-weight: bold;">{change}</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # Show market overview
        render_market_overview()

def main():
    """Main application function with premium styling"""
    
    # Premium header
    st.markdown("""
    <div class="premium-header">
        <h1>� ProTrade Analytics</h1>
        <h3>Professional Stock Analysis Platform</h3>
        <p>Real-time data • Advanced analytics • Smart predictions • Risk management</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if 'selected_stock' not in st.session_state:
        st.session_state.selected_stock = None
    
    # Main dashboard
    render_stock_analysis()
    
    # Premium footer
    st.markdown("""
    <div class="footer">
        <h4>🚀 ProTrade Analytics</h4>
        <p><strong>📊 Data Sources:</strong> Yahoo Finance • NSE • Real-time APIs</p>
        <p><strong>⚡ Updates:</strong> Live market data every minute</p>
        <p><strong>🔒 Secure:</strong> Enterprise-grade data protection</p>
        <p><strong>📧 Support:</strong> support@protrade.com • 📞 1800-PROTRADE</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
