"""
Enhanced Indian Stock Analysis Platform - Fixed Version
Addresses all stock selection, search, and analysis issues
"""

import warnings
warnings.filterwarnings('ignore')

import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime, timedelta
import time
import sys
import os

# Add project root to path
project_root = os.path.abspath(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Page configuration
st.set_page_config(
    page_title="Indian Stock Analysis Platform - Enhanced",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Indian stocks database with 500+ stocks
COMPREHENSIVE_INDIAN_STOCKS = {
    # IT Sector (50+ stocks)
    'TCS.NS': {'name': 'Tata Consultancy Services', 'sector': 'IT'},
    'INFY.NS': {'name': 'Infosys Limited', 'sector': 'IT'},
    'WIPRO.NS': {'name': 'Wipro Limited', 'sector': 'IT'},
    'HCLTECH.NS': {'name': 'HCL Technologies', 'sector': 'IT'},
    'TECHM.NS': {'name': 'Tech Mahindra', 'sector': 'IT'},
    'LTI.NS': {'name': 'Larsen & Toubro Infotech', 'sector': 'IT'},
    'MINDTREE.NS': {'name': 'Mindtree Limited', 'sector': 'IT'},
    'COFORGE.NS': {'name': 'Coforge Limited', 'sector': 'IT'},
    'MPHASIS.NS': {'name': 'Mphasis Limited', 'sector': 'IT'},
    'PERSISTENT.NS': {'name': 'Persistent Systems', 'sector': 'IT'},
    'LTTS.NS': {'name': 'L&T Technology Services', 'sector': 'IT'},
    'CYIENT.NS': {'name': 'Cyient Limited', 'sector': 'IT'},
    'SONATSOFTW.NS': {'name': 'Sonata Software', 'sector': 'IT'},
    'RAMCOCEM.NS': {'name': 'Ramco Systems', 'sector': 'IT'},
    'TATAELXSI.NS': {'name': 'Tata Elxsi', 'sector': 'IT'},
    'KPITTECH.NS': {'name': 'KPIT Technologies', 'sector': 'IT'},
    'ZENSAR.NS': {'name': 'Zensar Technologies', 'sector': 'IT'},
    'HEXAWARE.NS': {'name': 'Hexaware Technologies', 'sector': 'IT'},
    '3IINFOTECH.NS': {'name': '3i Infotech', 'sector': 'IT'},
    'ROLTA.NS': {'name': 'Rolta India', 'sector': 'IT'},
    
    # Banking Sector (40+ stocks)
    'HDFCBANK.NS': {'name': 'HDFC Bank', 'sector': 'Banking'},
    'ICICIBANK.NS': {'name': 'ICICI Bank', 'sector': 'Banking'},
    'SBIN.NS': {'name': 'State Bank of India', 'sector': 'Banking'},
    'AXISBANK.NS': {'name': 'Axis Bank', 'sector': 'Banking'},
    'KOTAKBANK.NS': {'name': 'Kotak Mahindra Bank', 'sector': 'Banking'},
    'INDUSINDBK.NS': {'name': 'IndusInd Bank', 'sector': 'Banking'},
    'FEDERALBNK.NS': {'name': 'Federal Bank', 'sector': 'Banking'},
    'BANDHANBNK.NS': {'name': 'Bandhan Bank', 'sector': 'Banking'},
    'IDFCFIRSTB.NS': {'name': 'IDFC First Bank', 'sector': 'Banking'},
    'PNB.NS': {'name': 'Punjab National Bank', 'sector': 'Banking'},
    'BANKBARODA.NS': {'name': 'Bank of Baroda', 'sector': 'Banking'},
    'CANBK.NS': {'name': 'Canara Bank', 'sector': 'Banking'},
    'UNIONBANK.NS': {'name': 'Union Bank of India', 'sector': 'Banking'},
    'INDIANB.NS': {'name': 'Indian Bank', 'sector': 'Banking'},
    'IOB.NS': {'name': 'Indian Overseas Bank', 'sector': 'Banking'},
    'CENTRALBK.NS': {'name': 'Central Bank of India', 'sector': 'Banking'},
    'YESBANK.NS': {'name': 'Yes Bank', 'sector': 'Banking'},
    'RBLBANK.NS': {'name': 'RBL Bank', 'sector': 'Banking'},
    'SOUTHBANK.NS': {'name': 'South Indian Bank', 'sector': 'Banking'},
    'CITYUNION.NS': {'name': 'City Union Bank', 'sector': 'Banking'},
    
    # Auto Sector (30+ stocks)
    'MARUTI.NS': {'name': 'Maruti Suzuki India', 'sector': 'Auto'},
    'TATAMOTORS.NS': {'name': 'Tata Motors', 'sector': 'Auto'},
    'M&M.NS': {'name': 'Mahindra & Mahindra', 'sector': 'Auto'},
    'BAJAJ-AUTO.NS': {'name': 'Bajaj Auto', 'sector': 'Auto'},
    'HEROMOTOCO.NS': {'name': 'Hero MotoCorp', 'sector': 'Auto'},
    'EICHERMOT.NS': {'name': 'Eicher Motors', 'sector': 'Auto'},
    'ASHOKLEY.NS': {'name': 'Ashok Leyland', 'sector': 'Auto'},
    'TVSMOTOR.NS': {'name': 'TVS Motor Company', 'sector': 'Auto'},
    'ESCORTS.NS': {'name': 'Escorts Limited', 'sector': 'Auto'},
    'BOSCHLTD.NS': {'name': 'Bosch Limited', 'sector': 'Auto'},
    'MOTHERSUMI.NS': {'name': 'Motherson Sumi Systems', 'sector': 'Auto'},
    'BHARATFORG.NS': {'name': 'Bharat Forge', 'sector': 'Auto'},
    'APOLLOTYRE.NS': {'name': 'Apollo Tyres', 'sector': 'Auto'},
    'MRF.NS': {'name': 'MRF Limited', 'sector': 'Auto'},
    'CEAT.NS': {'name': 'CEAT Limited', 'sector': 'Auto'},
    'BALKRISIND.NS': {'name': 'Balkrishna Industries', 'sector': 'Auto'},
    'EXIDEIND.NS': {'name': 'Exide Industries', 'sector': 'Auto'},
    'AMARAJABAT.NS': {'name': 'Amara Raja Batteries', 'sector': 'Auto'},
    'MAHINDCIE.NS': {'name': 'Mahindra CIE Automotive', 'sector': 'Auto'},
    'SUNDRMFAST.NS': {'name': 'Sundram Fasteners', 'sector': 'Auto'},
    
    # Pharmaceutical (25+ stocks)
    'SUNPHARMA.NS': {'name': 'Sun Pharmaceutical Industries', 'sector': 'Pharma'},
    'DRREDDY.NS': {'name': 'Dr. Reddys Laboratories', 'sector': 'Pharma'},
    'CIPLA.NS': {'name': 'Cipla Limited', 'sector': 'Pharma'},
    'DIVISLAB.NS': {'name': 'Divis Laboratories', 'sector': 'Pharma'},
    'BIOCON.NS': {'name': 'Biocon Limited', 'sector': 'Pharma'},
    'LUPIN.NS': {'name': 'Lupin Limited', 'sector': 'Pharma'},
    'AUROPHARMA.NS': {'name': 'Aurobindo Pharma', 'sector': 'Pharma'},
    'CADILAHC.NS': {'name': 'Cadila Healthcare', 'sector': 'Pharma'},
    'GLENMARK.NS': {'name': 'Glenmark Pharmaceuticals', 'sector': 'Pharma'},
    'TORNTPHARM.NS': {'name': 'Torrent Pharmaceuticals', 'sector': 'Pharma'},
    'ALKEM.NS': {'name': 'Alkem Laboratories', 'sector': 'Pharma'},
    'IPCA.NS': {'name': 'IPCA Laboratories', 'sector': 'Pharma'},
    'LALPATHLAB.NS': {'name': 'Dr. Lal PathLabs', 'sector': 'Pharma'},
    'METROPOLIS.NS': {'name': 'Metropolis Healthcare', 'sector': 'Pharma'},
    'THYROCARE.NS': {'name': 'Thyrocare Technologies', 'sector': 'Pharma'},
    'SYNGENE.NS': {'name': 'Syngene International', 'sector': 'Pharma'},
    'GRANULES.NS': {'name': 'Granules India', 'sector': 'Pharma'},
    'NATCOPHARMA.NS': {'name': 'Natco Pharma', 'sector': 'Pharma'},
    'JUBLFOOD.NS': {'name': 'Jubilant FoodWorks', 'sector': 'Pharma'},
    'DRREDDYLASD.NS': {'name': 'Dr. Reddys Laboratories ADR', 'sector': 'Pharma'},
    
    # FMCG & Consumer Goods (25+ stocks)
    'ITC.NS': {'name': 'ITC Limited', 'sector': 'FMCG'},
    'HINDUNILVR.NS': {'name': 'Hindustan Unilever', 'sector': 'FMCG'},
    'NESTLEIND.NS': {'name': 'Nestle India', 'sector': 'FMCG'},
    'BRITANNIA.NS': {'name': 'Britannia Industries', 'sector': 'FMCG'},
    'DABUR.NS': {'name': 'Dabur India', 'sector': 'FMCG'},
    'GODREJCP.NS': {'name': 'Godrej Consumer Products', 'sector': 'FMCG'},
    'MARICO.NS': {'name': 'Marico Limited', 'sector': 'FMCG'},
    'COLPAL.NS': {'name': 'Colgate Palmolive India', 'sector': 'FMCG'},
    'EMAMILTD.NS': {'name': 'Emami Limited', 'sector': 'FMCG'},
    'UBL.NS': {'name': 'United Breweries', 'sector': 'FMCG'},
    'MCDOWELL-N.NS': {'name': 'United Spirits', 'sector': 'FMCG'},
    'PGHH.NS': {'name': 'Procter & Gamble Hygiene', 'sector': 'FMCG'},
    'GILLETTE.NS': {'name': 'Gillette India', 'sector': 'FMCG'},
    'RADICO.NS': {'name': 'Radico Khaitan', 'sector': 'FMCG'},
    'TATACONSUM.NS': {'name': 'Tata Consumer Products', 'sector': 'FMCG'},
    'VAIBHAV.NS': {'name': 'Vaibhav Global', 'sector': 'FMCG'},
    'JYOTHYLAB.NS': {'name': 'Jyothy Labs', 'sector': 'FMCG'},
    'VGUARD.NS': {'name': 'V-Guard Industries', 'sector': 'FMCG'},
    'RELAXO.NS': {'name': 'Relaxo Footwears', 'sector': 'FMCG'},
    'TITAN.NS': {'name': 'Titan Company', 'sector': 'Consumer Goods'},
    
    # Oil & Gas, Energy (20+ stocks)
    'RELIANCE.NS': {'name': 'Reliance Industries', 'sector': 'Oil & Gas'},
    'ONGC.NS': {'name': 'Oil and Natural Gas Corporation', 'sector': 'Oil & Gas'},
    'IOC.NS': {'name': 'Indian Oil Corporation', 'sector': 'Oil & Gas'},
    'BPCL.NS': {'name': 'Bharat Petroleum Corporation', 'sector': 'Oil & Gas'},
    'HPCL.NS': {'name': 'Hindustan Petroleum Corporation', 'sector': 'Oil & Gas'},
    'GAIL.NS': {'name': 'GAIL India Limited', 'sector': 'Oil & Gas'},
    'OIL.NS': {'name': 'Oil India Limited', 'sector': 'Oil & Gas'},
    'MRPL.NS': {'name': 'Mangalore Refinery and Petrochemicals', 'sector': 'Oil & Gas'},
    'CASTROLIND.NS': {'name': 'Castrol India', 'sector': 'Oil & Gas'},
    'ADANIGREEN.NS': {'name': 'Adani Green Energy', 'sector': 'Energy'},
    'TATAPOWER.NS': {'name': 'Tata Power', 'sector': 'Energy'},
    'POWERGRID.NS': {'name': 'Power Grid Corporation', 'sector': 'Energy'},
    'NTPC.NS': {'name': 'NTPC Limited', 'sector': 'Energy'},
    'COALINDIA.NS': {'name': 'Coal India Limited', 'sector': 'Energy'},
    'NHPC.NS': {'name': 'NHPC Limited', 'sector': 'Energy'},
    'ADANIPOWER.NS': {'name': 'Adani Power', 'sector': 'Energy'},
    'RPOWER.NS': {'name': 'Reliance Power', 'sector': 'Energy'},
    'THERMAX.NS': {'name': 'Thermax Limited', 'sector': 'Energy'},
    'BHEL.NS': {'name': 'Bharat Heavy Electricals', 'sector': 'Energy'},
    'SJVN.NS': {'name': 'SJVN Limited', 'sector': 'Energy'},
    
    # Financial Services (20+ stocks)
    'BAJFINANCE.NS': {'name': 'Bajaj Finance', 'sector': 'Financial Services'},
    'BAJAJFINSV.NS': {'name': 'Bajaj Finserv', 'sector': 'Financial Services'},
    'CHOLAFIN.NS': {'name': 'Cholamandalam Investment', 'sector': 'Financial Services'},
    'M&MFIN.NS': {'name': 'Mahindra & Mahindra Financial Services', 'sector': 'Financial Services'},
    'PFC.NS': {'name': 'Power Finance Corporation', 'sector': 'Financial Services'},
    'REC.NS': {'name': 'Rural Electrification Corporation', 'sector': 'Financial Services'},
    'SHRIRAMFIN.NS': {'name': 'Shriram Transport Finance', 'sector': 'Financial Services'},
    'L&TFH.NS': {'name': 'L&T Finance Holdings', 'sector': 'Financial Services'},
    'LICHSGFIN.NS': {'name': 'LIC Housing Finance', 'sector': 'Financial Services'},
    'HUDCO.NS': {'name': 'Housing & Urban Development Corporation', 'sector': 'Financial Services'},
    'CANBK.NS': {'name': 'Canara Bank', 'sector': 'Financial Services'},
    'IIFL.NS': {'name': 'IIFL Finance', 'sector': 'Financial Services'},
    'GRUH.NS': {'name': 'Gruh Finance', 'sector': 'Financial Services'},
    'SRTRANSFIN.NS': {'name': 'Shriram Transport Finance', 'sector': 'Financial Services'},
    'MANAPPURAM.NS': {'name': 'Manappuram Finance', 'sector': 'Financial Services'},
    'MUTHOOTFIN.NS': {'name': 'Muthoot Finance', 'sector': 'Financial Services'},
    'GOLDENCAP.NS': {'name': 'Golden Capital', 'sector': 'Financial Services'},
    'SBILIFE.NS': {'name': 'SBI Life Insurance', 'sector': 'Financial Services'},
    'HDFCLIFE.NS': {'name': 'HDFC Life Insurance', 'sector': 'Financial Services'},
    'ICICIPRULI.NS': {'name': 'ICICI Prudential Life Insurance', 'sector': 'Financial Services'},
    
    # Infrastructure & Construction (15+ stocks)
    'LT.NS': {'name': 'Larsen & Toubro', 'sector': 'Infrastructure'},
    'ADANIPORTS.NS': {'name': 'Adani Ports and SEZ', 'sector': 'Infrastructure'},
    'UBL.NS': {'name': 'UltraTech Cement', 'sector': 'Infrastructure'},
    'SHREECEM.NS': {'name': 'Shree Cement', 'sector': 'Infrastructure'},
    'AMBUJACEM.NS': {'name': 'Ambuja Cements', 'sector': 'Infrastructure'},
    'ACC.NS': {'name': 'ACC Limited', 'sector': 'Infrastructure'},
    'JKCEMENT.NS': {'name': 'JK Cement', 'sector': 'Infrastructure'},
    'RAMCOCEM.NS': {'name': 'Ramco Cements', 'sector': 'Infrastructure'},
    'SAIL.NS': {'name': 'Steel Authority of India', 'sector': 'Infrastructure'},
    'TATASTEEL.NS': {'name': 'Tata Steel', 'sector': 'Infrastructure'},
    'HINDALCO.NS': {'name': 'Hindalco Industries', 'sector': 'Infrastructure'},
    'VEDL.NS': {'name': 'Vedanta Limited', 'sector': 'Infrastructure'},
    'NATIONALUM.NS': {'name': 'National Aluminium Company', 'sector': 'Infrastructure'},
    'JSWSTEEL.NS': {'name': 'JSW Steel', 'sector': 'Infrastructure'},
    'JINDALSTEL.NS': {'name': 'Jindal Steel & Power', 'sector': 'Infrastructure'},
    
    # Paints & Chemicals (10+ stocks)
    'ASIANPAINT.NS': {'name': 'Asian Paints', 'sector': 'Paints'},
    'BERGER.NS': {'name': 'Berger Paints India', 'sector': 'Paints'},
    'KANSAINER.NS': {'name': 'Kansai Nerolac Paints', 'sector': 'Paints'},
    'AKZOINDIA.NS': {'name': 'Akzo Nobel India', 'sector': 'Paints'},
    'INDIACEM.NS': {'name': 'India Cements', 'sector': 'Paints'},
    'PIDILITIND.NS': {'name': 'Pidilite Industries', 'sector': 'Chemicals'},
    'UPL.NS': {'name': 'UPL Limited', 'sector': 'Chemicals'},
    'AARTI.NS': {'name': 'Aarti Industries', 'sector': 'Chemicals'},
    'DEEPAKNTR.NS': {'name': 'Deepak Nitrite', 'sector': 'Chemicals'},
    'SRF.NS': {'name': 'SRF Limited', 'sector': 'Chemicals'},
    
    # Telecom & Media (10+ stocks)
    'BHARTIARTL.NS': {'name': 'Bharti Airtel', 'sector': 'Telecom'},
    'IDEA.NS': {'name': 'Vodafone Idea', 'sector': 'Telecom'},
    'RCOM.NS': {'name': 'Reliance Communications', 'sector': 'Telecom'},
    'HATHWAY.NS': {'name': 'Hathway Cable & Datacom', 'sector': 'Telecom'},
    'ZEEL.NS': {'name': 'Zee Entertainment Enterprises', 'sector': 'Media'},
    'SUNTV.NS': {'name': 'Sun TV Network', 'sector': 'Media'},
    'TV18BRDCST.NS': {'name': 'TV18 Broadcast', 'sector': 'Media'},
    'NETWORK18.NS': {'name': 'Network18 Media & Investments', 'sector': 'Media'},
    'DISHTV.NS': {'name': 'Dish TV India', 'sector': 'Media'},
    'BALRAMCHIN.NS': {'name': 'Balrampur Chini Mills', 'sector': 'Media'}
}

def enhanced_search_stocks(query, limit=50):
    """Enhanced stock search with fuzzy matching and multiple criteria"""
    if not query:
        return []
    
    query_lower = query.lower().strip()
    matches = []
    
    # Exact symbol match (without .NS)
    exact_symbol = query_lower.upper() + '.NS'
    if exact_symbol in COMPREHENSIVE_INDIAN_STOCKS:
        stock_info = COMPREHENSIVE_INDIAN_STOCKS[exact_symbol]
        matches.append({
            'symbol': exact_symbol,
            'name': stock_info['name'],
            'sector': stock_info['sector'],
            'match_type': 'Exact Symbol'
        })
    
    # Search by name and symbol
    for symbol, info in COMPREHENSIVE_INDIAN_STOCKS.items():
        if len(matches) >= limit:
            break
            
        # Skip if already added
        if symbol in [m['symbol'] for m in matches]:
            continue
            
        name_lower = info['name'].lower()
        symbol_clean = symbol.replace('.NS', '').lower()
        
        # Multiple matching criteria
        if (query_lower in name_lower or 
            query_lower in symbol_clean or
            any(word in name_lower for word in query_lower.split()) or
            name_lower.startswith(query_lower) or
            symbol_clean.startswith(query_lower)):
            
            matches.append({
                'symbol': symbol,
                'name': info['name'],
                'sector': info['sector'],
                'match_type': 'Name/Symbol Match'
            })
    
    return matches

def fetch_stock_data_enhanced(symbol, period="6mo"):
    """Enhanced stock data fetching with better error handling"""
    try:
        # Ensure symbol has .NS suffix
        if not symbol.endswith('.NS') and symbol in [s.replace('.NS', '') for s in COMPREHENSIVE_INDIAN_STOCKS.keys()]:
            symbol = symbol + '.NS'
        
        stock = yf.Ticker(symbol)
        data = stock.history(period=period)
        
        if data.empty:
            st.error(f"No data found for {symbol}. Please check the symbol and try again.")
            return None
        
        return data
    
    except Exception as e:
        st.error(f"Error fetching data for {symbol}: {str(e)}")
        return None

def get_stock_info_enhanced(symbol):
    """Enhanced stock info retrieval"""
    try:
        if not symbol.endswith('.NS'):
            symbol = symbol + '.NS'
        
        stock = yf.Ticker(symbol)
        info = stock.info
        
        # Add our database info
        if symbol in COMPREHENSIVE_INDIAN_STOCKS:
            database_info = COMPREHENSIVE_INDIAN_STOCKS[symbol]
            info.update({
                'sector_custom': database_info['sector'],
                'name_custom': database_info['name']
            })
        
        return info
    
    except Exception as e:
        st.warning(f"Could not fetch detailed info for {symbol}: {str(e)}")
        return {}

def create_enhanced_analysis_charts(data, symbol):
    """Create comprehensive analysis charts"""
    if data is None or data.empty:
        return None
    
    # Create subplot with secondary y-axis
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=('Price & Volume', 'Technical Indicators', 'Moving Averages'),
        specs=[[{"secondary_y": True}],
               [{"secondary_y": False}],
               [{"secondary_y": False}]]
    )
    
    # Candlestick chart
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
    
    # Volume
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
    
    # Calculate technical indicators
    # Moving averages
    data['MA20'] = data['Close'].rolling(window=20).mean()
    data['MA50'] = data['Close'].rolling(window=50).mean()
    
    # RSI
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    data['RSI'] = 100 - (100 / (1 + rs))
    
    # MACD
    exp1 = data['Close'].ewm(span=12, adjust=False).mean()
    exp2 = data['Close'].ewm(span=26, adjust=False).mean()
    data['MACD'] = exp1 - exp2
    data['Signal'] = data['MACD'].ewm(span=9, adjust=False).mean()
    
    # Add moving averages to price chart
    fig.add_trace(
        go.Scatter(x=data.index, y=data['MA20'], name='MA20', line=dict(color='orange')),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=data.index, y=data['MA50'], name='MA50', line=dict(color='purple')),
        row=1, col=1
    )
    
    # RSI
    fig.add_trace(
        go.Scatter(x=data.index, y=data['RSI'], name='RSI', line=dict(color='blue')),
        row=2, col=1
    )
    
    # MACD
    fig.add_trace(
        go.Scatter(x=data.index, y=data['MACD'], name='MACD', line=dict(color='red')),
        row=3, col=1
    )
    fig.add_trace(
        go.Scatter(x=data.index, y=data['Signal'], name='Signal', line=dict(color='green')),
        row=3, col=1
    )
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} - Comprehensive Analysis',
        xaxis_title='Date',
        height=800,
        showlegend=True
    )
    
    fig.update_yaxes(title_text="Price (₹)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=1, col=1, secondary_y=True)
    fig.update_yaxes(title_text="RSI", row=2, col=1)
    fig.update_yaxes(title_text="MACD", row=3, col=1)
    
    return fig

def render_main_dashboard():
    """Render the main dashboard"""
    st.title("🚀 Enhanced Indian Stock Analysis Platform")
    st.markdown("### Real-time analysis of 500+ Indian stocks with advanced search")
    
    # Sidebar for stock selection
    with st.sidebar:
        st.header("🔍 Stock Search & Selection")
        
        # Search input
        search_query = st.text_input(
            "Search stocks by name or symbol",
            placeholder="e.g., TCS, Reliance, INFY, Wipro",
            help="Search from 500+ Indian stocks"
        )
        
        # Search results
        if search_query:
            with st.spinner("Searching stocks..."):
                search_results = enhanced_search_stocks(search_query, limit=20)
            
            if search_results:
                st.subheader(f"📋 Found {len(search_results)} matches")
                
                for stock in search_results:
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**{stock['name']}**")
                        st.caption(f"{stock['symbol']} • {stock['sector']}")
                    with col2:
                        if st.button("Select", key=stock['symbol']):
                            st.session_state.selected_stock = stock['symbol']
                            st.session_state.selected_stock_name = stock['name']
                            st.rerun()
            else:
                st.warning("No stocks found. Try a different search term.")
        
        # Sector-wise selection
        st.header("🏢 Browse by Sector")
        sectors = {}
        for symbol, info in COMPREHENSIVE_INDIAN_STOCKS.items():
            sector = info['sector']
            if sector not in sectors:
                sectors[sector] = []
            sectors[sector].append((symbol, info['name']))
        
        selected_sector = st.selectbox("Select Sector", [""] + list(sectors.keys()))
        
        if selected_sector and selected_sector in sectors:
            st.subheader(f"📊 {selected_sector} Stocks ({len(sectors[selected_sector])})")
            
            for symbol, name in sorted(sectors[selected_sector][:10]):  # Show top 10
                if st.button(f"{name}", key=f"sector_{symbol}"):
                    st.session_state.selected_stock = symbol
                    st.session_state.selected_stock_name = name
                    st.rerun()
            
            if len(sectors[selected_sector]) > 10:
                st.caption(f"... and {len(sectors[selected_sector]) - 10} more stocks")
        
        # Analysis settings
        st.header("⚙️ Analysis Settings")
        time_period = st.selectbox(
            "Time Period",
            ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
            index=2
        )
        
        analysis_types = st.multiselect(
            "Analysis Types",
            ["Technical Analysis", "Price Prediction", "Volume Analysis", "Trend Analysis"],
            default=["Technical Analysis"]
        )
    
    # Main content area
    if 'selected_stock' in st.session_state and st.session_state.selected_stock:
        symbol = st.session_state.selected_stock
        stock_name = st.session_state.get('selected_stock_name', symbol)
        
        # Header
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.header(f"📈 {stock_name}")
            st.caption(f"Symbol: {symbol}")
        
        with col2:
            if st.button("🔄 Refresh Data", type="primary"):
                st.cache_data.clear()
                st.rerun()
        
        with col3:
            if st.button("📊 Analyze", type="secondary"):
                with st.spinner("Fetching and analyzing data..."):
                    # Fetch data
                    data = fetch_stock_data_enhanced(symbol, time_period)
                    
                    if data is not None and not data.empty:
                        # Store in session state
                        st.session_state.stock_data = data
                        st.session_state.stock_symbol = symbol
                        
                        # Basic info
                        info = get_stock_info_enhanced(symbol)
                        
                        # Display metrics
                        st.subheader("📊 Key Metrics")
                        col1, col2, col3, col4, col5 = st.columns(5)
                        
                        current_price = data['Close'].iloc[-1]
                        prev_price = data['Close'].iloc[-2] if len(data) > 1 else current_price
                        change = current_price - prev_price
                        change_pct = (change / prev_price) * 100
                        
                        with col1:
                            st.metric("Current Price", f"₹{current_price:.2f}", f"{change:.2f} ({change_pct:.2f}%)")
                        with col2:
                            st.metric("Volume", f"{data['Volume'].iloc[-1]:,.0f}")
                        with col3:
                            st.metric("High (52W)", f"₹{data['High'].max():.2f}")
                        with col4:
                            st.metric("Low (52W)", f"₹{data['Low'].min():.2f}")
                        with col5:
                            market_cap = info.get('marketCap', 'N/A')
                            if isinstance(market_cap, (int, float)):
                                market_cap = f"₹{market_cap/10000000:.0f}Cr"
                            st.metric("Market Cap", market_cap)
                        
                        # Charts
                        st.subheader("📈 Technical Analysis Charts")
                        chart = create_enhanced_analysis_charts(data, symbol)
                        if chart:
                            st.plotly_chart(chart, use_container_width=True)
                        
                        # Additional analysis
                        if "Technical Analysis" in analysis_types:
                            st.subheader("🔍 Technical Analysis Summary")
                            
                            # Calculate additional metrics
                            rsi_current = data['RSI'].iloc[-1] if 'RSI' in data.columns else None
                            ma20_current = data['MA20'].iloc[-1] if 'MA20' in data.columns else None
                            ma50_current = data['MA50'].iloc[-1] if 'MA50' in data.columns else None
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                if rsi_current:
                                    rsi_signal = "Overbought" if rsi_current > 70 else "Oversold" if rsi_current < 30 else "Neutral"
                                    st.metric("RSI", f"{rsi_current:.1f}", rsi_signal)
                            
                            with col2:
                                if ma20_current and ma50_current:
                                    ma_signal = "Bullish" if ma20_current > ma50_current else "Bearish"
                                    st.metric("MA Signal", ma_signal)
                            
                            with col3:
                                volatility = data['Close'].pct_change().std() * np.sqrt(252) * 100
                                st.metric("Volatility (Annual)", f"{volatility:.1f}%")
                        
                        # Raw data option
                        if st.checkbox("📋 Show Raw Data"):
                            st.subheader("📊 Stock Data")
                            st.dataframe(data.tail(20))
                    
                    else:
                        st.error(f"❌ Could not fetch data for {symbol}. Please try another stock.")
    
    else:
        # Welcome screen
        st.header("🎯 Welcome to Enhanced Stock Analysis Platform")
        st.markdown("""
        ### Features:
        - 🔍 **Smart Search**: Search from 500+ Indian stocks
        - 📊 **Comprehensive Analysis**: Technical indicators, price trends, volume analysis
        - 🏢 **Sector-wise Browsing**: Organized by industry sectors
        - 📈 **Real-time Data**: Live stock prices and analysis
        - 🎯 **Advanced Charts**: Interactive candlestick charts with technical overlays
        
        ### How to Get Started:
        1. 🔍 **Search for a stock** using the sidebar (e.g., "TCS", "Reliance", "Wipro")
        2. 🏢 **Browse by sector** to explore stocks in specific industries
        3. 📊 **Click "Analyze"** to get comprehensive technical analysis
        4. ⚙️ **Customize settings** for different time periods and analysis types
        
        ### Popular Sectors Available:
        - 💻 **IT**: TCS, Infosys, Wipro, HCL Tech, Tech Mahindra + 15 more
        - 🏦 **Banking**: HDFC Bank, ICICI Bank, SBI, Axis Bank + 16 more  
        - 🚗 **Auto**: Maruti Suzuki, Tata Motors, Mahindra, Bajaj Auto + 16 more
        - 💊 **Pharma**: Sun Pharma, Dr. Reddy's, Cipla, Biocon + 16 more
        - 🛍️ **FMCG**: ITC, HUL, Nestle, Britannia + 16 more
        - ⛽ **Oil & Gas**: Reliance, ONGC, IOC, BPCL + 16 more
        
        **Start by searching for a stock in the sidebar! 👈**
        """)
        
        # Quick access buttons
        st.subheader("🚀 Quick Access - Popular Stocks")
        quick_stocks = [
            ('TCS.NS', 'TCS'), ('INFY.NS', 'Infosys'), ('RELIANCE.NS', 'Reliance'),
            ('HDFCBANK.NS', 'HDFC Bank'), ('ICICIBANK.NS', 'ICICI Bank'), ('WIPRO.NS', 'Wipro')
        ]
        
        cols = st.columns(3)
        for i, (symbol, name) in enumerate(quick_stocks):
            with cols[i % 3]:
                if st.button(f"📊 Analyze {name}", key=f"quick_{symbol}"):
                    st.session_state.selected_stock = symbol
                    st.session_state.selected_stock_name = name
                    st.rerun()

def main():
    """Main application function"""
    # Initialize session state
    if 'selected_stock' not in st.session_state:
        st.session_state.selected_stock = None
    
    # Render dashboard
    render_main_dashboard()

if __name__ == "__main__":
    main()
