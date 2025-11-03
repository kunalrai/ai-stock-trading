import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Import custom modules
from src.api_client import FinnhubClient
from src.kite_client import KiteClient
from src.technical_indicators import TechnicalAnalysis
from src.trading_signals import TradingSignals
from src.stock_scanner import StockScanner

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')

# Initialize components
try:
    kite_client = KiteClient()
    use_kite = True
    print(f"✓ Kite client initialized (Authenticated: {kite_client.is_authenticated()})")
except Exception as e:
    print(f"✗ Kite client initialization failed: {e}")
    kite_client = None
    use_kite = False

finnhub_client = FinnhubClient()
technical_analysis = TechnicalAnalysis()
trading_signals = TradingSignals()
stock_scanner = StockScanner()

@app.route('/')
def dashboard():
    """Main dashboard page"""
    # Check if Kite is authenticated
    kite_authenticated = use_kite and kite_client.is_authenticated() if use_kite else False
    return render_template('dashboard.html', kite_authenticated=kite_authenticated, use_kite=use_kite)

@app.route('/kite/login')
def kite_login():
    """Redirect to Kite login"""
    if not use_kite:
        return jsonify({'error': 'Kite client not available'}), 500
    
    try:
        login_url = kite_client.get_login_url()
        return jsonify({'login_url': login_url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/kite/callback')
def kite_callback():
    """Handle Kite login callback"""
    if not use_kite:
        return jsonify({'error': 'Kite client not available'}), 500
    
    try:
        request_token = request.args.get('request_token')
        if not request_token:
            return jsonify({'error': 'No request token provided'}), 400
        
        api_secret = os.getenv('ZERODHA_SECRET')
        if not api_secret:
            return jsonify({'error': 'ZERODHA_SECRET not configured'}), 500
        
        # Generate session
        session_data = kite_client.generate_session(request_token, api_secret)
        
        # Save access token to environment (in production, save to secure storage)
        os.environ['ZERODHA_ACCESS_TOKEN'] = session_data['access_token']
        
        return jsonify({
            'success': True,
            'message': 'Kite authentication successful',
            'user_id': session_data.get('user_id'),
            'user_name': session_data.get('user_name')
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stock/<symbol>')
def get_stock_data(symbol):
    """Get stock data for a specific symbol"""
    try:
        # Try Kite API first, fallback to Finnhub
        if use_kite and kite_client:
            # Remove .NS suffix for Kite API (NSE is default)
            clean_symbol = symbol.replace('.NS', '')
            quote_data = kite_client.get_quote(clean_symbol, 'NSE')
            candle_data = kite_client.get_candles(clean_symbol, '5', 50, 'NSE')
        else:
            # Fallback to Finnhub
            quote_data = finnhub_client.get_quote(symbol)
            candle_data = finnhub_client.get_candles(symbol, '5', 50)  # 5-min, 50 periods
        
        if not candle_data:
            return jsonify({'error': 'No data available'}), 404
        
        # Calculate technical indicators
        df = pd.DataFrame(candle_data)
        indicators = technical_analysis.calculate_all_indicators(df)
        
        # Generate trading signals
        signals = trading_signals.generate_signals(indicators)
        
        response_data = {
            'symbol': symbol,
            'current_price': quote_data.get('c', 0),
            'change': quote_data.get('d', 0),
            'change_percent': quote_data.get('dp', 0),
            'indicators': indicators,
            'signals': signals,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response_data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/scan')
def scan_stocks():
    """Scan multiple stocks for trading opportunities"""
    try:
        # Get symbols - use Kite format (no .NS suffix)
        if use_kite and kite_client:
            default_symbols = 'RELIANCE,TCS,INFY,HDFCBANK,ITC,LT,SBIN,BHARTIARTL,KOTAKBANK,HINDUNILVR'
        else:
            default_symbols = 'RELIANCE.NS,TCS.NS,INFY.NS,HDFCBANK.NS,ITC.NS'
        
        symbols = request.args.get('symbols', default_symbols).split(',')
        
        # Get filter parameters
        min_confidence = float(request.args.get('min_confidence', 60))
        min_volume = int(request.args.get('min_volume', 0))
        volume_ratio = float(request.args.get('volume_ratio', 0.8))  # 80% of average volume
        signal_filter = request.args.get('signal_type', 'ALL')
        
        results = []
        for symbol in symbols:
            try:
                stock_data = get_stock_analysis(symbol.strip())
                if stock_data:
                    results.append(stock_data)
            except Exception as e:
                print(f"Error processing {symbol}: {e}")
                continue
        
        # Apply filters using stock scanner
        if results:
            signal_types = ['LONG', 'SHORT'] if signal_filter == 'ALL' else [signal_filter]
            filtered_results = stock_scanner.filter_signals(
                results, 
                min_confidence=min_confidence,
                signal_types=signal_types,
                min_volume=min_volume,
                volume_ratio=volume_ratio
            )
            
            # Sort by confidence and volume ratio
            filtered_results.sort(
                key=lambda x: (x.get('confidence', 0), x.get('volume_ratio', 0)), 
                reverse=True
            )
            
            return jsonify({
                'results': filtered_results,
                'total_scanned': len(results),
                'filtered_count': len(filtered_results),
                'filters_applied': {
                    'min_confidence': min_confidence,
                    'min_volume': min_volume,
                    'volume_ratio': volume_ratio,
                    'signal_type': signal_filter
                }
            })
        else:
            return jsonify({'results': [], 'total_scanned': 0, 'filtered_count': 0})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/kite/status')
def kite_status():
    """Get Kite authentication status"""
    if not use_kite or not kite_client:
        return jsonify({'available': False, 'message': 'Kite client not available'})
    
    authenticated = kite_client.is_authenticated()
    
    if authenticated:
        try:
            profile = kite_client.get_profile()
            return jsonify({
                'available': True,
                'authenticated': True,
                'user_id': profile.get('user_id'),
                'user_name': profile.get('user_name'),
                'broker': profile.get('broker'),
                'mode': 'live'
            })
        except Exception as e:
            return jsonify({
                'available': True,
                'authenticated': False,
                'error': str(e),
                'mode': 'demo'
            })
    else:
        return jsonify({
            'available': True,
            'authenticated': False,
            'login_url': kite_client.get_login_url(),
            'mode': 'demo'
        })

def get_stock_analysis(symbol):
    """Helper function to analyze a single stock"""
    try:
        # Choose API based on availability
        if use_kite and kite_client:
            clean_symbol = symbol.replace('.NS', '')
            quote_data = kite_client.get_quote(clean_symbol, 'NSE')
            candle_data = kite_client.get_candles(clean_symbol, '5', 50, 'NSE')
        else:
            # Fallback to Finnhub
            quote_data = finnhub_client.get_quote(symbol)
            candle_data = finnhub_client.get_candles(symbol, '5', 50)
        
        if not candle_data:
            return None
        
        # Process data
        df = pd.DataFrame(candle_data)
        indicators = technical_analysis.calculate_all_indicators(df)
        signals = trading_signals.generate_signals(indicators)
        
        return {
            'symbol': symbol,
            'current_price': quote_data.get('c', 0),
            'change_percent': quote_data.get('dp', 0),
            **signals
        }
    
    except Exception as e:
        print(f"Error analyzing {symbol}: {e}")
        return None

@app.route('/api/indicators/<symbol>')
def get_indicators(symbol):
    """Get detailed technical indicators for a symbol"""
    try:
        # Fetch 5-minute data
        candle_data_5m = finnhub_client.get_candles(symbol, '5', 100)
        # Fetch 4-hour data for longer-term context
        candle_data_4h = finnhub_client.get_candles(symbol, '240', 50)
        
        if not candle_data_5m or not candle_data_4h:
            return jsonify({'error': 'Insufficient data'}), 404
        
        # Process 5-minute data
        df_5m = pd.DataFrame(candle_data_5m)
        indicators_5m = technical_analysis.calculate_all_indicators(df_5m)
        
        # Process 4-hour data
        df_4h = pd.DataFrame(candle_data_4h)
        indicators_4h = technical_analysis.calculate_all_indicators(df_4h)
        
        return jsonify({
            'symbol': symbol,
            'timeframes': {
                '5m': indicators_5m,
                '4h': indicators_4h
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)