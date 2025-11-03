"""
Test script for Kite API integration
"""

import os
import sys
from datetime import datetime

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

def test_kite_client():
    """Test Kite client functionality"""
    print("Testing Kite API Client...")
    
    try:
        from src.kite_client import KiteClient
        
        # Initialize client
        client = KiteClient()
        print("✓ Kite client initialized")
        
        # Test demo functionality (works without authentication)
        print("\nTesting demo functionality:")
        
        # Test demo quote
        demo_quote = client.get_demo_quote('RELIANCE')
        print(f"✓ Demo quote for RELIANCE: ₹{demo_quote['c']}")
        
        # Test demo candles
        demo_candles = client.get_demo_candles('TCS', '5', 10)
        print(f"✓ Demo candles for TCS: {len(demo_candles)} candles")
        
        # Test instruments (requires authentication for real data)
        print(f"\nAuthentication status: {client.is_authenticated()}")
        
        if client.is_authenticated():
            print("✓ Client is authenticated - testing live data...")
            
            # Test live quote
            try:
                quote = client.get_quote('RELIANCE')
                if quote:
                    print(f"✓ Live quote for RELIANCE: ₹{quote['c']}")
                else:
                    print("⚠ No live quote data received")
            except Exception as e:
                print(f"⚠ Live quote test failed: {e}")
            
            # Test live candles
            try:
                candles = client.get_candles('INFY', '5', 10)
                if candles:
                    print(f"✓ Live candles for INFY: {len(candles)} candles")
                else:
                    print("⚠ No live candle data received")
            except Exception as e:
                print(f"⚠ Live candles test failed: {e}")
        
        else:
            print("ℹ Client not authenticated - using demo data")
            print("To test live data:")
            print("1. Set ZERODHA_SECRET in .env file")
            print("2. Run the Flask app and authenticate via web interface")
            print("3. Or use the authentication flow programmatically")
        
        return True
        
    except Exception as e:
        print(f"✗ Kite client test failed: {e}")
        return False

def test_indian_stocks():
    """Test with popular Indian stock symbols"""
    print("\nTesting Indian Stock Symbols:")
    
    try:
        from src.kite_client import KiteClient
        
        client = KiteClient()
        indian_stocks = client.get_indian_stocks_list()
        
        print(f"✓ Popular Indian stocks: {len(indian_stocks)} symbols")
        
        # Test a few symbols with demo data
        test_symbols = indian_stocks[:3]  # First 3 symbols
        
        for symbol in test_symbols:
            quote = client.get_demo_quote(symbol)
            print(f"  {symbol}: ₹{quote['c']} ({quote['dp']:+.2f}%)")
        
        return True
        
    except Exception as e:
        print(f"✗ Indian stocks test failed: {e}")
        return False

def test_technical_analysis_with_kite():
    """Test technical analysis with Kite data"""
    print("\nTesting Technical Analysis with Kite Data:")
    
    try:
        from src.kite_client import KiteClient
        from src.technical_indicators import TechnicalAnalysis
        from src.trading_signals import TradingSignals
        import pandas as pd
        
        # Initialize components
        kite_client = KiteClient()
        ta = TechnicalAnalysis()
        signals = TradingSignals()
        
        # Get demo data for RELIANCE
        candles = kite_client.get_demo_candles('RELIANCE', '5', 100)
        
        if len(candles) < 50:
            print("⚠ Insufficient candle data")
            return False
        
        # Convert to DataFrame
        df = pd.DataFrame(candles)
        print(f"✓ Got {len(df)} candles for analysis")
        
        # Calculate indicators
        indicators = ta.calculate_all_indicators(df)
        print(f"✓ Technical indicators calculated")
        print(f"  Current Price: ₹{indicators.get('current_price', 0):.2f}")
        print(f"  EMA 20: ₹{indicators.get('current_ema_20', 0):.2f}")
        print(f"  MACD: {indicators.get('current_macd', 0):.3f}")
        print(f"  RSI (7): {indicators.get('current_rsi_7', 0):.1f}")
        
        # Generate trading signals
        trading_signals = signals.generate_signals(indicators)
        print(f"✓ Trading signals generated")
        print(f"  Signal: {trading_signals.get('signal', 'N/A')}")
        print(f"  Confidence: {trading_signals.get('confidence', 0):.1f}%")
        print(f"  Entry: ₹{trading_signals.get('entry_price', 0):.2f}")
        print(f"  Stop Loss: ₹{trading_signals.get('stop_loss', 0):.2f}")
        print(f"  Take Profit: ₹{trading_signals.get('take_profit', 0):.2f}")
        
        return True
        
    except Exception as e:
        print(f"✗ Technical analysis test failed: {e}")
        return False

def test_integration():
    """Test integration with main app functions"""
    print("\nTesting App Integration:")
    
    try:
        # Test that main app can import Kite client
        import app
        print("✓ Main app imports successfully")
        
        # Check if Kite client is initialized
        if hasattr(app, 'kite_client'):
            print("✓ Kite client available in app")
        else:
            print("⚠ Kite client not found in app")
        
        return True
        
    except Exception as e:
        print(f"✗ Integration test failed: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("AI Stock Trading Dashboard - Kite API Test")
    print("=" * 60)
    
    tests = [
        test_kite_client,
        test_indian_stocks, 
        test_technical_analysis_with_kite,
        test_integration
    ]
    
    passed = 0
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"Test failed with error: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All Kite API tests passed!")
        print("\nNext steps:")
        print("1. Set ZERODHA_SECRET in .env file for full authentication")
        print("2. Start the Flask app: python app.py")
        print("3. Open http://localhost:5000")
        print("4. Click 'Connect to Kite API' to authenticate")
    else:
        print("❌ Some tests failed - check the errors above")
    
    print("=" * 60)
    
    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)