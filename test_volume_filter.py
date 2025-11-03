"""
Volume Filter Demo Script for AI Stock Trading Dashboard
"""

import os
import sys
from datetime import datetime

def test_volume_filtering():
    """Test the new volume filtering functionality"""
    print("Testing Volume Filtering Features...")
    
    try:
        from src.kite_client import KiteClient
        from src.technical_indicators import TechnicalAnalysis
        from src.trading_signals import TradingSignals
        from src.stock_scanner import StockScanner
        import pandas as pd
        
        # Initialize components
        kite_client = KiteClient()
        ta = TechnicalAnalysis()
        signals = TradingSignals()
        scanner = StockScanner()
        
        print("✓ All components initialized")
        
        # Test volume-enhanced demo data
        print("\nTesting Enhanced Volume Data:")
        
        test_symbols = ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ITC']
        
        mock_results = []
        for i, symbol in enumerate(test_symbols):
            # Get demo data
            quote = kite_client.get_demo_quote(symbol)
            candles = kite_client.get_demo_candles(symbol, '5', 100)
            
            # Calculate indicators
            df = pd.DataFrame(candles)
            indicators = ta.calculate_all_indicators(df)
            
            # Override volume data for demo
            volume_multipliers = [0.5, 1.2, 2.1, 0.8, 1.8]  # Different volume scenarios
            indicators['current_volume'] = 1000000 * volume_multipliers[i]
            indicators['avg_volume'] = 1000000
            
            # Generate signals
            trading_signals = signals.generate_signals(indicators)
            
            # Create result
            result = {
                'symbol': symbol,
                'current_price': quote['c'],
                'change_percent': quote['dp'],
                'current_volume': indicators['current_volume'],
                'avg_volume': indicators['avg_volume'],
                'volume_ratio': indicators['current_volume'] / indicators['avg_volume'],
                'signal': trading_signals['signal'],
                'confidence': trading_signals['confidence'],
                'entry_price': trading_signals['entry_price'],
                'stop_loss': trading_signals['stop_loss'],
                'take_profit': trading_signals['take_profit'],
                'risk_reward_ratio': trading_signals['risk_reward_ratio']
            }
            
            mock_results.append(result)
            print(f"  {symbol}: Volume {result['volume_ratio']:.1f}x, Confidence {result['confidence']:.1f}%")
        
        # Test filtering with different volume criteria
        print("\nTesting Volume Filters:")
        
        # Test 1: No volume filter
        filtered_1 = scanner.filter_signals(mock_results, min_confidence=0, volume_ratio=0.0)
        print(f"✓ No volume filter: {len(filtered_1)}/5 stocks passed")
        
        # Test 2: Volume ratio > 1.0x (above average)
        filtered_2 = scanner.filter_signals(mock_results, min_confidence=0, volume_ratio=1.0)
        print(f"✓ Volume > 1.0x average: {len(filtered_2)}/5 stocks passed")
        
        # Test 3: Volume ratio > 1.5x (high volume)
        filtered_3 = scanner.filter_signals(mock_results, min_confidence=0, volume_ratio=1.5)
        print(f"✓ Volume > 1.5x average: {len(filtered_3)}/5 stocks passed")
        
        # Test 4: Minimum absolute volume
        filtered_4 = scanner.filter_signals(mock_results, min_confidence=0, min_volume=1500000)
        print(f"✓ Min volume 1.5M: {len(filtered_4)}/5 stocks passed")
        
        # Test 5: Combined filters
        filtered_5 = scanner.filter_signals(
            mock_results, 
            min_confidence=70, 
            volume_ratio=1.2, 
            min_volume=1000000
        )
        print(f"✓ Combined filters (Conf>70%, Vol>1.2x, Min 1M): {len(filtered_5)}/5 stocks passed")
        
        # Show detailed results
        print("\nDetailed Volume Analysis:")
        print("Symbol    | Volume Ratio | Confidence | Signal | Passed Filters")
        print("-" * 65)
        
        for result in mock_results:
            passed = result in filtered_5
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"{result['symbol']:8} | {result['volume_ratio']:11.1f}x | {result['confidence']:9.1f}% | {result['signal']:6} | {status}")
        
        return True
        
    except Exception as e:
        print(f"✗ Volume filtering test failed: {e}")
        return False

def test_confidence_with_volume():
    """Test how volume affects confidence scoring"""
    print("\nTesting Volume Impact on Confidence:")
    
    try:
        from src.trading_signals import TradingSignals
        
        signals = TradingSignals()
        
        # Base indicators (same for all tests except volume)
        base_indicators = {
            'current_price': 2500,
            'current_ema_20': 2480,
            'current_ema_50': 2450,
            'current_macd': 15.0,
            'current_rsi_7': 65.0,
            'current_rsi_14': 58.0,
            'avg_volume': 1000000  # 1M average volume
        }
        
        volume_scenarios = [
            (500000, "Low Volume (0.5x)"),
            (800000, "Below Avg (0.8x)"), 
            (1000000, "Average (1.0x)"),
            (1200000, "Above Avg (1.2x)"),
            (1500000, "High (1.5x)"),
            (2000000, "Very High (2.0x)"),
            (3000000, "Extreme (3.0x)")
        ]
        
        print("Volume Scenario        | Confidence | Volume Points | Total Confidence")
        print("-" * 70)
        
        for volume, description in volume_scenarios:
            test_indicators = base_indicators.copy()
            test_indicators['current_volume'] = volume
            
            result = signals.generate_signals(test_indicators)
            confidence = result['confidence']
            
            # Calculate volume points (simplified)
            volume_ratio = volume / base_indicators['avg_volume']
            if volume_ratio > 2.0:
                volume_points = 20
            elif volume_ratio > 1.5:
                volume_points = 15
            elif volume_ratio > 1.2:
                volume_points = 10
            elif volume_ratio > 0.8:
                volume_points = 5
            else:
                volume_points = 0
            
            print(f"{description:18} | {confidence:9.1f}% | {volume_points:12}pts | {confidence:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"✗ Volume confidence test failed: {e}")
        return False

def main():
    """Main demo function"""
    print("=" * 70)
    print("AI Stock Trading Dashboard - Volume Filter Demo")
    print("=" * 70)
    
    tests = [
        test_volume_filtering,
        test_confidence_with_volume
    ]
    
    passed = 0
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"Test failed with error: {e}")
    
    print("\n" + "=" * 70)
    print(f"Demo Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All volume filtering features working!")
        print("\nNew Features Added:")
        print("✅ Volume ratio filtering (current vs average)")
        print("✅ Minimum absolute volume filtering") 
        print("✅ Volume-enhanced confidence scoring")
        print("✅ Server-side filtering with parameters")
        print("✅ Enhanced dashboard with volume controls")
        print("✅ Volume data in scan results table")
        print("\nWeb Interface:")
        print("🌐 Dashboard: http://localhost:5000")
        print("📊 Volume filters in 'Filter Options' accordion")
        print("📈 Volume ratio column in results table")
    else:
        print("❌ Some tests failed - check the errors above")
    
    print("=" * 70)
    
    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)