#!/usr/bin/env python3
"""
Command Line Interface for Stock Analysis and Prediction
"""

import argparse
import sys
from stock_analyzer import StockAnalyzer, quick_analysis
from data_fetcher import get_popular_stocks
import json

def main():
    parser = argparse.ArgumentParser(
        description="Stock Analysis and Prediction Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py AAPL                    # Quick analysis of Apple stock
  python cli.py AAPL --period 1y        # 1 year analysis
  python cli.py GOOGL --detailed        # Detailed analysis with JSON output
  python cli.py --popular               # Show popular stocks
        """
    )
    
    parser.add_argument("symbol", nargs="?", help="Stock symbol to analyze (e.g., AAPL, GOOGL)")
    parser.add_argument("--period", "-p", default="6mo", 
                       choices=['1mo', '3mo', '6mo', '1y', '2y', '5y'],
                       help="Analysis period (default: 6mo)")
    parser.add_argument("--interval", "-i", default="1d",
                       choices=['1d', '1wk', '1mo'],
                       help="Data interval (default: 1d)")
    parser.add_argument("--detailed", "-d", action="store_true",
                       help="Show detailed analysis with JSON output")
    parser.add_argument("--popular", action="store_true",
                       help="Show list of popular stocks")
    parser.add_argument("--json", "-j", action="store_true",
                       help="Output results in JSON format")
    
    args = parser.parse_args()
    
    if args.popular:
        print("\\n📈 Popular Stocks:")
        print("=" * 50)
        popular_stocks = get_popular_stocks()
        for i, stock in enumerate(popular_stocks, 1):
            print(f"{i:2d}. {stock}")
        print("\\nUse any of these symbols for analysis.")
        return
    
    if not args.symbol:
        parser.print_help()
        print("\\n❌ Error: Please provide a stock symbol or use --popular to see available stocks.")
        sys.exit(1)
    
    symbol = args.symbol.upper()
    
    try:
        print(f"\\n🔍 Analyzing {symbol}...")
        print("=" * 60)
        
        if args.detailed:
            # Detailed analysis
            analyzer = StockAnalyzer(symbol, args.period, args.interval)
            results = analyzer.get_complete_analysis()
            
            if 'error' in results:
                print(f"❌ Error: {results['error']}")
                sys.exit(1)
            
            if args.json:
                # Output JSON
                print(json.dumps(results, indent=2, default=str))
            else:
                # Print detailed summary
                analyzer.print_summary()
                
                # Additional details
                print("\\n" + "=" * 60)
                print("📊 DETAILED METRICS:")
                
                tech_analysis = results.get('technical_analysis', {})
                print(f"\\n🔧 Technical Analysis:")
                print(f"  Momentum Score: {tech_analysis.get('momentum_score', 0):.1f}/100")
                
                volatility = tech_analysis.get('volatility_metrics', {})
                print(f"  Price Volatility: {volatility.get('price_volatility', 0):.2f}%")
                print(f"  ATR: ${volatility.get('atr', 0):.2f}")
                
                support_resistance = tech_analysis.get('support_resistance', {})
                print(f"\\n📈 Support/Resistance:")
                print(f"  Support: ${support_resistance.get('support', 0):.2f}")
                print(f"  Resistance: ${support_resistance.get('resistance', 0):.2f}")
                print(f"  Pivot Point: ${support_resistance.get('pivot_point', 0):.2f}")
                
                # Breakout Analysis
                breakout_analysis = results.get('breakout_analysis', {})
                if breakout_analysis:
                    print(f"\n🚀 Breakout Analysis:")
                    print(f"  Overall Score: {breakout_analysis.get('overall_breakout_score', 0):.1f}/100")
                    print(f"  Direction: {breakout_analysis.get('breakout_direction', 'Neutral')}")
                    print(f"  Strength: {breakout_analysis.get('breakout_strength', 'None')}")
                    print(f"  Probability: {breakout_analysis.get('breakout_probability', 0):.1%}")
                    
                    # Show detected breakouts
                    detected_count = 0
                    breakout_types = ['resistance_breakouts', 'support_breakdowns', 'bollinger_breakouts', 
                                    'volume_breakouts', 'consolidation_breakouts', 'pattern_breakouts']
                    
                    for breakout_type in breakout_types:
                        breakout_data = breakout_analysis.get(breakout_type, {})
                        if breakout_data.get('detected', False):
                            detected_count += 1
                            print(f"  • {breakout_type.replace('_', ' ').title()}: {breakout_data.get('score', 0):.0f}/100")
                    
                    if detected_count == 0:
                        print("  • No significant breakouts detected")
                
                ml_analysis = results.get('ml_analysis', {})
                model_performance = ml_analysis.get('model_performance', {})
                
                if model_performance:
                    print(f"\\n🤖 Model Performance:")
                    for model, perf in model_performance.items():
                        if 'r2' in perf:
                            print(f"  {model.replace('_', ' ').title()}: R² = {perf['r2']:.3f}")
        
        else:
            # Quick analysis
            results = quick_analysis(symbol, args.period)
            
            if 'error' in results:
                print(f"❌ Error: {results['error']}")
                sys.exit(1)
            
            if args.json:
                print(json.dumps(results, indent=2, default=str))
    
    except KeyboardInterrupt:
        print("\\n\\n⚠️ Analysis interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\\n❌ An error occurred: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
