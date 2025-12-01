#!/usr/bin/env python3
"""
Real-time Stock Autocomplete Search
Provides instant suggestions as user types, like modern trading apps
"""

import streamlit as st
import asyncio
import threading
import time
from typing import List, Dict, Any
from live_stock_search import LiveStockSearchEngine

class RealTimeStockAutocomplete:
    """
    Real-time autocomplete search for stocks
    Shows suggestions as user types, just like Groww/Upstox
    """
    
    def __init__(self):
        self.search_engine = LiveStockSearchEngine()
        self.cache = {}  # Cache results to avoid repeated API calls
        self.last_query = ""
        self.last_results = []
        
    def get_quick_suggestions(self, query: str, limit: int = 8) -> List[Dict[str, Any]]:
        """
        Get quick suggestions for autocomplete
        Uses caching and optimized search
        """
        if not query or len(query) < 2:
            return []
            
        query = query.strip().upper()
        
        # Check cache first
        if query in self.cache:
            return self.cache[query][:limit]
        
        try:
            # Quick search with limited results
            results = self.search_engine.comprehensive_stock_search(query, limit=limit)
            
            # Cache the results
            self.cache[query] = results
            
            # Clean cache if it gets too large
            if len(self.cache) > 50:
                # Keep only recent entries
                items = list(self.cache.items())
                self.cache = dict(items[-25:])
            
            return results[:limit]
            
        except Exception as e:
            print(f"Quick search error: {e}")
            return []
    
    def render_autocomplete_search(self):
        """
        Render the autocomplete search component
        """
        st.markdown("### 🔍 Real-time Stock Search")
        
        # Create a unique key for the search input
        search_key = "stock_search_autocomplete"
        
        # Input field
        query = st.text_input(
            "Start typing any stock name...",
            placeholder="e.g., TATA, ADANI, RELIANCE, ZOMATO...",
            key=search_key,
            help="💡 Suggestions appear as you type!"
        )
        
        # Real-time suggestions
        if query and len(query) >= 2:
            # Show loading indicator for very short time
            with st.spinner("🔍 Finding stocks..."):
                suggestions = self.get_quick_suggestions(query, limit=8)
            
            if suggestions:
                st.markdown(f"**📋 Found {len(suggestions)} suggestions:**")
                
                # Create suggestion buttons
                cols = st.columns(min(len(suggestions), 2))  # Max 2 columns
                
                for i, stock in enumerate(suggestions):
                    col = cols[i % 2]  # Alternate between columns
                    
                    with col:
                        # Create an attractive button for each suggestion
                        button_text = f"**{stock['name'][:30]}**\n`{stock['symbol']}` • {stock.get('exchange', 'NSE')}"
                        
                        if st.button(
                            button_text,
                            key=f"suggestion_{stock['symbol']}_{i}",
                            help=f"Click to analyze {stock['name']}",
                            use_container_width=True
                        ):
                            # Set selected stock in session state
                            st.session_state.selected_stock = stock['symbol']
                            st.session_state.selected_stock_name = stock['name']
                            st.rerun()
                
                # Additional quick actions
                st.markdown("---")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🔄 Search More", use_container_width=True):
                        # Clear cache and search again
                        self.cache.clear()
                        st.rerun()
                
                with col2:
                    if st.button("📈 View All Results", use_container_width=True):
                        # Show detailed results
                        st.session_state.show_detailed_search = True
                        st.rerun()
                        
            else:
                st.info(f"🔍 No stocks found for '{query}'. Try a different search term.")
                
                # Suggest popular searches
                st.markdown("**💡 Try searching for:**")
                popular_searches = ["TATA", "RELIANCE", "ADANI", "HDFC", "INFOSYS", "BAJAJ"]
                
                cols = st.columns(3)
                for i, search_term in enumerate(popular_searches):
                    col = cols[i % 3]
                    with col:
                        if st.button(f"🔍 {search_term}", key=f"popular_{search_term}"):
                            st.session_state[search_key] = search_term
                            st.rerun()
        
        elif query and len(query) == 1:
            st.info("💡 Type at least 2 characters to see suggestions")
        
        return query

def enhanced_stock_search_component():
    """
    Enhanced stock search component with real-time autocomplete
    """
    autocomplete = RealTimeStockAutocomplete()
    
    # Add some styling
    st.markdown("""
    <style>
    .stock-suggestion {
        background-color: #f0f2f6;
        border-radius: 8px;
        padding: 10px;
        margin: 5px 0;
        border-left: 3px solid #1f77b4;
    }
    </style>
    """, unsafe_allow_html=True)
    
    return autocomplete.render_autocomplete_search()

if __name__ == "__main__":
    # Test the autocomplete component
    st.set_page_config(page_title="Stock Autocomplete Test", page_icon="🔍")
    
    st.title("🔍 Real-time Stock Autocomplete Test")
    
    # Initialize session state
    if 'selected_stock' not in st.session_state:
        st.session_state.selected_stock = None
    if 'selected_stock_name' not in st.session_state:
        st.session_state.selected_stock_name = None
    
    # Render the component
    query = enhanced_stock_search_component()
    
    # Show selected stock
    if st.session_state.selected_stock:
        st.success(f"✅ Selected: {st.session_state.selected_stock_name} ({st.session_state.selected_stock})")
        
        if st.button("🔄 Search Again"):
            st.session_state.selected_stock = None
            st.session_state.selected_stock_name = None
            st.rerun()
