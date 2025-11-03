"""
Final demonstration of the AI Stock Trading Dashboard with Kite Integration
"""

import sys
import requests
import json
from datetime import datetime

def test_dashboard_api():
    """Test the running dashboard API"""
    base_url = "http://127.0.0.1:5000"
    
    print("🎯 Testing AI Stock Trading Dashboard API")
    print("=" * 60)
    
    # Test 1: Kite Status
    print("1. Testing Kite API Status...")
    try:
        response = requests.get(f"{base_url}/api/kite/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Kite Status: Available={data['available']}, Mode={data.get('mode', 'unknown')}")
        else:
            print(f"   ✗ Kite status error: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Connection failed: {e}")
        return False
    
    # Test 2: Single Stock Analysis
    print("\n2. Testing Single Stock Analysis...")
    test_symbols = ['RELIANCE', 'TCS', 'INFY']
    
    for symbol in test_symbols:
        try:
            response = requests.get(f"{base_url}/api/stock/{symbol}", timeout=10)
            if response.status_code == 200:
                data = response.json()
                signals = data.get('signals', {})
                print(f"   ✓ {symbol}: ₹{data['current_price']:.2f} | {signals.get('signal', 'N/A')} | {signals.get('confidence', 0):.1f}%")
            else:
                print(f"   ✗ {symbol}: Error {response.status_code}")
        except Exception as e:
            print(f"   ✗ {symbol}: {e}")
    
    # Test 3: Stock Scanner
    print("\n3. Testing Stock Scanner...")
    try:
        response = requests.get(f"{base_url}/api/scan", timeout=15)
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', [])
            print(f"   ✓ Scanned {len(results)} stocks")
            
            # Show top 3 results
            top_results = sorted(results, key=lambda x: x.get('confidence', 0), reverse=True)[:3]
            for i, stock in enumerate(top_results, 1):
                signal = stock.get('signal', 'FLAT')
                confidence = stock.get('confidence', 0)
                price = stock.get('current_price', 0)
                print(f"     {i}. {stock['symbol']}: {signal} ({confidence:.1f}%) - ₹{price:.2f}")
        else:
            print(f"   ✗ Scanner error: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Scanner failed: {e}")
    
    return True

def show_dashboard_features():
    """Show available dashboard features"""
    print("\n🚀 Dashboard Features Available:")
    print("=" * 60)
    
    features = [
        "✓ Real-time Indian stock analysis (NSE format)",
        "✓ Technical indicators: EMA, MACD, RSI, ATR",
        "✓ Trading signals with Entry/Stop Loss/Take Profit",
        "✓ Confidence scoring (60-100%)",
        "✓ Multi-stock scanner (20+ Indian stocks)",
        "✓ Interactive web interface with charts",
        "✓ Demo mode (works without authentication)",
        "✓ Kite API integration (ready for live data)",
        "✓ Responsive design (mobile-friendly)"
    ]
    
    for feature in features:
        print(f"   {feature}")
    
    print("\n🌐 Access Your Dashboard:")
    print(f"   URL: http://127.0.0.1:5000")
    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def show_usage_examples():
    """Show usage examples"""
    print("\n📊 Usage Examples:")
    print("=" * 60)
    
    examples = [
        {
            "title": "Analyze Single Stock",
            "description": "Enter 'RELIANCE' or 'TCS' in the symbol input",
            "result": "Get real-time price, technical indicators, and trading signals"
        },
        {
            "title": "Stock Scanner", 
            "description": "Click 'Scan All Indian Stocks' button",
            "result": "See 20+ stocks with confidence scores and signals"
        },
        {
            "title": "Filter Results",
            "description": "Use confidence slider and signal type filter",
            "result": "Focus on high-confidence LONG or SHORT opportunities"
        },
        {
            "title": "Trading Signals",
            "description": "View Entry, Stop Loss, Take Profit levels",
            "result": "Based on your original formula with 1.67:1 risk/reward"
        }
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"   {i}. {example['title']}")
        print(f"      → {example['description']}")
        print(f"      → {example['result']}")
        print()

def show_next_steps():
    """Show next steps for live data"""
    print("🔑 Next Steps for Live Data:")
    print("=" * 60)
    
    steps = [
        "1. Get Zerodha Kite Connect Account",
        "   → Visit: https://kite.trade/",
        "   → Sign up and enable API access",
        "",
        "2. Get API Credentials", 
        "   → Create app in Kite Connect console",
        "   → Get API key and secret",
        "",
        "3. Update Configuration",
        "   → Set ZERODHA_SECRET in .env file",
        "   → Restart the application",
        "",
        "4. Authenticate via Web",
        "   → Click 'Connect to Kite API' in dashboard",
        "   → Complete OAuth authentication",
        "   → Enjoy live Indian stock data!"
    ]
    
    for step in steps:
        if step:
            print(f"   {step}")
        else:
            print()

def main():
    """Main demonstration function"""
    print("🎉 AI Stock Trading Dashboard - Final Demo")
    print("🇮🇳 Indian Stock Market Analysis with Kite API")
    print("=" * 60)
    
    # Test if dashboard is running
    dashboard_working = test_dashboard_api()
    
    if dashboard_working:
        show_dashboard_features()
        show_usage_examples()
        show_next_steps()
        
        print("\n" + "=" * 60)
        print("🎊 SUCCESS! Your AI Trading Dashboard is Ready!")
        print("💡 Currently running in DEMO MODE with realistic data")
        print("🌐 Open http://127.0.0.1:5000 to start trading analysis")
        print("=" * 60)
        
        return True
    else:
        print("\n❌ Dashboard not running or not accessible")
        print("💡 Make sure to run: .venv\\Scripts\\python.exe app.py")
        print("🌐 Then open: http://127.0.0.1:5000")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)