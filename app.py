"""
Main application file for the Indian Stock Analysis Platform
Clean, professional implementation using organized project structure
"""

import warnings
warnings.filterwarnings('ignore')

import streamlit as st
import sys
import os

# Add project root to Python path
project_root = os.path.abspath(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import the dashboard with error handling
try:
    from src.ui.dashboard import run_dashboard
except ImportError as e:
    st.error(f"Import error: {e}")
    st.error("Please ensure all required packages are installed and the project structure is correct.")
    st.stop()

def main():
    """Main application entry point"""
    try:
        # Set page configuration
        st.set_page_config(
            page_title="Indian Stock Analysis Platform",
            page_icon="📈",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Run the dashboard
        run_dashboard()
        
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.error("Please check the console for detailed error information.")
        
        # Show debug information in development
        with st.expander("Debug Information"):
            st.write("**Error Details:**")
            st.exception(e)
            
            st.write("**Python Path:**")
            for path in sys.path:
                st.write(f"- {path}")
            
            st.write("**Current Directory:**")
            st.write(os.getcwd())
            
            st.write("**Project Structure Check:**")
            required_paths = [
                "src/",
                "src/core/",
                "src/data/",
                "src/analysis/",
                "src/ml/",
                "src/ui/",
                "src/utils/"
            ]
            
            for path in required_paths:
                exists = os.path.exists(path)
                st.write(f"- {path}: {'✅' if exists else '❌'}")


if __name__ == "__main__":
    main()
