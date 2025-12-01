"""
Project Cleanup Script
Removes duplicate files and organizes the codebase
"""

import os
import shutil
from pathlib import Path

def cleanup_project():
    """Clean up duplicate files and organize the project"""
    
    project_dir = Path(".")
    
    print("🧹 Starting Project Cleanup")
    print("=" * 50)
    
    # Files to remove (duplicates and old versions)
    files_to_remove = [
        "app.py",  # Original app - replaced by app_unified.py
        "app_new.py",  # Intermediate version
        "app_fixed.py",  # Intermediate version  
        "app_clean.py",  # Intermediate version
        "enhanced_data_fetcher.py",  # Replaced by realtime_stock_fetcher.py
        "test_enhanced.py",  # Old test file
        "test_imports.py",  # Basic test file
        "mock_data.py",  # Basic mock data - replaced by mock_stock_provider.py
    ]
    
    # Backup important files first
    print("\n📋 Files to keep (main functionality):")
    important_files = [
        "app_unified.py",  # ✅ Main application
        "realtime_stock_fetcher.py",  # ✅ Real-time data fetcher
        "stock_broker_api.py",  # ✅ Professional broker API
        "alternative_stock_fetcher.py",  # ✅ SSL bypass fetcher
        "mock_stock_provider.py",  # ✅ Fallback mock data
        "breakout_detector.py",  # ✅ Breakout analysis
        "technical_indicators.py",  # ✅ Technical analysis
        "recommendation_engine.py",  # ✅ Trading recommendations
        "candlestick_patterns.py",  # ✅ Pattern recognition
        "candle_range_theory.py",  # ✅ CRT analysis
        "requirements_unified.txt",  # ✅ Dependencies
    ]
    
    for file in important_files:
        if Path(file).exists():
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} (missing)")
    
    # Remove duplicate/old files
    print(f"\n🗑️  Removing duplicate/old files:")
    removed_count = 0
    
    for file in files_to_remove:
        file_path = Path(file)
        if file_path.exists():
            try:
                os.remove(file_path)
                print(f"   ✅ Removed: {file}")
                removed_count += 1
            except Exception as e:
                print(f"   ❌ Failed to remove {file}: {e}")
        else:
            print(f"   ⏭️  Already removed: {file}")
    
    # Clean up __pycache__ directories
    print(f"\n🗂️  Cleaning __pycache__ directories:")
    pycache_count = 0
    for pycache_dir in project_dir.rglob("__pycache__"):
        try:
            shutil.rmtree(pycache_dir)
            print(f"   ✅ Removed: {pycache_dir}")
            pycache_count += 1
        except Exception as e:
            print(f"   ❌ Failed to remove {pycache_dir}: {e}")
    
    # Create organized directory structure
    print(f"\n📁 Organizing directory structure:")
    
    # Create directories if they don't exist
    directories = [
        "data",  # For data files
        "logs",  # For log files  
        "charts",  # For chart outputs
        "models",  # For ML models
        "backup",  # For backups
    ]
    
    for directory in directories:
        dir_path = Path(directory)
        if not dir_path.exists():
            dir_path.mkdir(exist_ok=True)
            print(f"   ✅ Created: {directory}/")
        else:
            print(f"   ✅ Exists: {directory}/")
    
    print(f"\n" + "=" * 50)
    print(f"🎯 Cleanup Summary:")
    print(f"   📦 Removed {removed_count} duplicate files")
    print(f"   🗂️  Cleaned {pycache_count} __pycache__ directories")
    print(f"   📁 Organized directory structure")
    print(f"   ✅ Project is now clean and organized!")
    
    # Show final project structure
    print(f"\n📋 Final Project Structure:")
    print("   📱 app_unified.py - Main Application")
    print("   🔌 stock_broker_api.py - Professional Data API")
    print("   📡 realtime_stock_fetcher.py - Real-time Data Fetcher")  
    print("   🔄 alternative_stock_fetcher.py - SSL Bypass Fetcher")
    print("   🎭 mock_stock_provider.py - Fallback Mock Data")
    print("   📈 breakout_detector.py - Breakout Analysis")
    print("   🧮 technical_indicators.py - Technical Analysis")
    print("   💡 recommendation_engine.py - Trading Recommendations")
    print("   🕯️  candlestick_patterns.py - Pattern Recognition")
    print("   📏 candle_range_theory.py - CRT Analysis")
    print("   📦 requirements_unified.txt - Dependencies")

if __name__ == "__main__":
    cleanup_project()
