#!/usr/bin/env python3
"""
Complete setup and testing script for the Stock Analysis Application with Breakout Detection
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install all required packages"""
    print("� Installing required packages...")
    
    packages = [
        "yfinance",
        "pandas", 
        "numpy",
        "scikit-learn",
        "tensorflow",
        "plotly",
        "streamlit",
        "ta",
        "matplotlib",
        "seaborn"
    ]
    
    success_count = 0
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed successfully")
            success_count += 1
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
    
    print(f"\n📊 Installation summary: {success_count}/{len(packages)} packages installed")
    return success_count == len(packages)

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("Please use Python 3.8 or higher")
        return False

def test_imports():
    """Test all critical imports"""
    print("\n🔍 Testing imports...")
    
    try:
        import yfinance as yf
        import pandas as pd
        import numpy as np
        import sklearn
        import tensorflow as tf
        import plotly
        import streamlit
        import ta
        print("✅ All packages imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_basic_functionality():
    """Test basic stock data fetching"""
    print("\n📊 Testing basic functionality...")
    
    try:
        import yfinance as yf
        
        # Test data fetching
        ticker = yf.Ticker("AAPL")
        data = ticker.history(period="5d")
        
        if len(data) > 0:
            print(f"✅ Successfully fetched {len(data)} days of AAPL data")
            print(f"Latest close price: ${data['Close'].iloc[-1]:.2f}")
            return True
        else:
            print("❌ No data retrieved")
            return False
            
    except Exception as e:
        print(f"❌ Error testing functionality: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = ['models', 'logs', 'data', 'charts']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"📁 Directory already exists: {directory}")

def test_application_files():
    """Test if all application files exist"""
    print("\n📋 Checking application files...")
    
    required_files = [
        'app.py',
        'stock_analyzer.py', 
        'breakout_detector.py',
        'data_fetcher.py',
        'technical_indicators.py',
        'candlestick_patterns.py',
        'ml_models.py',
        'recommendation_engine.py',
        'breakout_charts.py',
        'cli.py'
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} found")
        else:
            print(f"❌ {file} missing")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n⚠️  Missing files: {missing_files}")
        print("Please ensure all application files are in the current directory.")
        return False
    
    return True

def run_quick_test():
    """Run a quick analysis test"""
    print("\n🧪 Running quick analysis test...")
    
    try:
        from stock_analyzer import StockAnalyzer
        
        # Quick test
        analyzer = StockAnalyzer("AAPL", period="5d")
        results = analyzer.get_complete_analysis()
        
        if 'error' not in results:
            print("✅ Stock analysis test passed")
            
            # Test breakout detection
            if 'breakout_analysis' in results:
                print("✅ Breakout detection test passed")
                return True
            else:
                print("⚠️  Breakout analysis not found in results")
                return False
        else:
            print(f"❌ Analysis test failed: {results['error']}")
            return False
            
    except Exception as e:
        print(f"❌ Quick test failed: {e}")
        return False

def launch_streamlit_app():
    """Launch the Streamlit web application"""
    print("\n🌐 Launching Streamlit application...")
    print("This will open in your default web browser...")
    print("Press Ctrl+C to stop the server when done.")
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n� Application stopped by user")
    except Exception as e:
        print(f"❌ Failed to launch app: {e}")

def run_cli_demo():
    """Run CLI demonstration"""
    print("\n💻 Running CLI demonstration...")
    
    try:
        subprocess.run([sys.executable, "cli.py", "AAPL"])
    except Exception as e:
        print(f"❌ CLI demo failed: {e}")

def main():
    """Main setup and testing routine"""
    print("🚀 STOCK ANALYSIS APPLICATION WITH BREAKOUT DETECTION")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Check if files exist
    if not test_application_files():
        return
    
    # Create directories
    create_directories()
    
    # Install requirements
    print("\n" + "="*60)
    if not install_requirements():
        print("❌ Package installation failed. Please install manually.")
        return
    
    # Test imports
    if not test_imports():
        print("❌ Import testing failed. Check package installation.")
        return
    
    # Test basic functionality
    if not test_basic_functionality():
        print("❌ Basic functionality test failed.")
        return
    
    # Run quick analysis test
    if not run_quick_test():
        print("❌ Quick analysis test failed.")
        return
    
    print("\n" + "="*60)
    print("🎉 ALL TESTS PASSED! APPLICATION IS READY!")
    print("="*60)
    
    print("\n🎯 AVAILABLE OPTIONS:")
    print("1. � Launch Streamlit Web Application")
    print("2. 💻 Run CLI Analysis Demo") 
    print("3. 📊 Show Usage Instructions")
    print("4. 🚪 Exit")
    
    while True:
        try:
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == '1':
                launch_streamlit_app()
                break
            elif choice == '2':
                run_cli_demo()
                break
            elif choice == '3':
                show_usage_instructions()
                break
            elif choice == '4':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1-4.")
                
        except KeyboardInterrupt:
            print("\n� Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

def show_usage_instructions():
    """Show detailed usage instructions"""
    print("\n📖 USAGE INSTRUCTIONS")
    print("="*50)
    
    print("\n🌐 WEB APPLICATION (Recommended):")
    print("   streamlit run app.py")
    print("   - Interactive dashboard with charts")
    print("   - Real-time analysis and breakout detection")
    print("   - Easy-to-use interface")
    
    print("\n💻 COMMAND LINE INTERFACE:")
    print("   python cli.py SYMBOL")
    print("   Example: python cli.py AAPL")
    print("   - Quick analysis in terminal")
    print("   - Detailed breakout reports")
    
    print("\n🐍 PYTHON INTEGRATION:")
    print("   from stock_analyzer import StockAnalyzer")
    print("   analyzer = StockAnalyzer('AAPL')")
    print("   results = analyzer.get_complete_analysis()")
    
    print("\n🚀 BREAKOUT ANALYSIS FEATURES:")
    print("   • Resistance/Support Breakouts")
    print("   • Volume Breakouts")
    print("   • Bollinger Band Breakouts") 
    print("   • Pattern Breakouts")
    print("   • Momentum Breakouts")
    print("   • Gap Breakouts")
    print("   • Consolidation Breakouts")
    print("   • Comprehensive Scoring System")
    
    print("\n📊 ANALYSIS INCLUDES:")
    print("   • Technical Indicators (20+ indicators)")
    print("   • Candlestick Pattern Recognition")
    print("   • Machine Learning Predictions")
    print("   • Buy/Sell Recommendations")
    print("   • Risk Assessment")
    print("   • Interactive Charts")
    
    print("\n⚠️  IMPORTANT DISCLAIMERS:")
    print("   • This is for educational purposes only")
    print("   • Not financial advice")
    print("   • Always do your own research")
    print("   • Past performance ≠ future results")

if __name__ == "__main__":
    main()
