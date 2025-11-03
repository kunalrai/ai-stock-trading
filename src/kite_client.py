import os
import requests
import time
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
import pandas as pd
from typing import Dict, List, Optional
import logging

class KiteClient:
    """
    Zerodha Kite API client for Indian stock market data
    
    This client handles:
    1. Authentication with Kite API
    2. Fetching real-time quotes
    3. Historical candlestick data
    4. Instrument data
    5. Market status
    """
    
    def __init__(self):
        self.api_key = os.getenv('ZERODHA_KEY')
        self.access_token = os.getenv('ZERODHA_ACCESS_TOKEN')  # Will be set after login
        
        if not self.api_key:
            raise ValueError("ZERODHA_KEY environment variable not set")
        
        # Initialize Kite Connect
        self.kite = KiteConnect(api_key=self.api_key)
        
        # Set access token if available
        if self.access_token:
            self.kite.set_access_token(self.access_token)
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # 10 requests per second max
        
        # Cache for instruments
        self.instruments_cache = {}
        self.instruments_last_updated = None
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def set_access_token(self, access_token: str):
        """Set access token after authentication"""
        self.access_token = access_token
        self.kite.set_access_token(access_token)
        self.logger.info("Access token set successfully")
    
    def get_login_url(self) -> str:
        """Get login URL for Kite authentication"""
        return self.kite.login_url()
    
    def generate_session(self, request_token: str, api_secret: str) -> Dict:
        """Generate session using request token"""
        try:
            data = self.kite.generate_session(request_token, api_secret=api_secret)
            self.set_access_token(data["access_token"])
            return data
        except Exception as e:
            self.logger.error(f"Error generating session: {e}")
            raise
    
    def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()
    
    def _check_auth(self):
        """Check if we have valid authentication"""
        if not self.access_token:
            raise ValueError("Access token not set. Please authenticate first.")
    
    def get_instruments(self, exchange: str = "NSE") -> List[Dict]:
        """
        Get instruments list for exchange
        
        Args:
            exchange: Exchange (NSE, BSE, NFO, etc.)
        """
        try:
            self._rate_limit()
            
            # Check cache
            cache_key = exchange
            current_time = datetime.now()
            
            if (cache_key in self.instruments_cache and 
                self.instruments_last_updated and
                (current_time - self.instruments_last_updated).seconds < 3600):  # 1 hour cache
                return self.instruments_cache[cache_key]
            
            # Fetch fresh data
            instruments = self.kite.instruments(exchange)
            
            # Update cache
            self.instruments_cache[cache_key] = instruments
            self.instruments_last_updated = current_time
            
            return instruments
            
        except Exception as e:
            self.logger.error(f"Error fetching instruments for {exchange}: {e}")
            return []
    
    def find_instrument_token(self, symbol: str, exchange: str = "NSE") -> Optional[int]:
        """
        Find instrument token for a given symbol
        
        Args:
            symbol: Trading symbol (e.g., 'RELIANCE', 'INFY')
            exchange: Exchange (NSE, BSE)
            
        Returns:
            Instrument token or None if not found
        """
        try:
            instruments = self.get_instruments(exchange)
            
            for instrument in instruments:
                if instrument['tradingsymbol'] == symbol and instrument['instrument_type'] == 'EQ':
                    return instrument['instrument_token']
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error finding instrument token for {symbol}: {e}")
            return None
    
    def get_quote(self, symbol: str, exchange: str = "NSE") -> Dict:
        """
        Get real-time quote for a symbol
        
        Args:
            symbol: Trading symbol (e.g., 'RELIANCE', 'INFY')
            exchange: Exchange (NSE, BSE)
            
        Returns:
            Quote data with current price, change, volume etc.
        """
        try:
            if not self.is_authenticated():
                # Fall back to demo data if not authenticated
                return self.get_demo_quote(symbol)
            
            self._rate_limit()
            
            # Find instrument token
            instrument_token = self.find_instrument_token(symbol, exchange)
            if not instrument_token:
                # If instrument not found, try demo data
                return self.get_demo_quote(symbol)
            
            # Get quote using instrument token
            instrument_key = f"{exchange}:{symbol}"
            quotes = self.kite.quote([instrument_key])
            
            if instrument_key in quotes:
                quote_data = quotes[instrument_key]
                
                # Format data to match our expected structure
                return {
                    'c': quote_data.get('last_price', 0),  # Current price
                    'd': quote_data.get('net_change', 0),   # Change
                    'dp': quote_data.get('net_change', 0) / quote_data.get('last_price', 1) * 100,  # Change %
                    'h': quote_data.get('ohlc', {}).get('high', 0),  # High
                    'l': quote_data.get('ohlc', {}).get('low', 0),   # Low
                    'o': quote_data.get('ohlc', {}).get('open', 0),  # Open
                    'pc': quote_data.get('ohlc', {}).get('close', 0), # Previous close
                    'v': quote_data.get('volume', 0),  # Volume
                    'symbol': symbol,
                    'exchange': exchange
                }
            else:
                return self.get_demo_quote(symbol)
                
        except Exception as e:
            self.logger.error(f"Error fetching quote for {symbol}: {e}")
            # Fall back to demo data on any error
            return self.get_demo_quote(symbol)
    
    def get_candles(self, symbol: str, timeframe: str, count: int = 100, 
                   exchange: str = "NSE") -> List[Dict]:
        """
        Get historical candlestick data
        
        Args:
            symbol: Trading symbol (e.g., 'RELIANCE', 'INFY')
            timeframe: Timeframe ('minute', '5minute', '15minute', 'hour', 'day')
            count: Number of candles (max depends on timeframe)
            exchange: Exchange (NSE, BSE)
            
        Returns:
            List of candle data with OHLCV
        """
        try:
            if not self.is_authenticated():
                # Fall back to demo data if not authenticated
                return self.get_demo_candles(symbol, timeframe, count)
            
            self._rate_limit()
            
            # Find instrument token
            instrument_token = self.find_instrument_token(symbol, exchange)
            if not instrument_token:
                # Fall back to demo data if instrument not found
                return self.get_demo_candles(symbol, timeframe, count)
            
            # Map our timeframe to Kite timeframe
            timeframe_map = {
                '1': 'minute',
                '5': '5minute', 
                '15': '15minute',
                '30': '30minute',
                '60': 'hour',
                '240': '4hour',  # Not directly supported, use day
                'D': 'day'
            }
            
            kite_timeframe = timeframe_map.get(timeframe, '5minute')
            
            # Calculate date range based on timeframe and count
            end_date = datetime.now()
            
            if kite_timeframe in ['minute', '5minute', '15minute', '30minute']:
                # For intraday data, go back enough days to get required candles
                start_date = end_date - timedelta(days=10)
            elif kite_timeframe == 'hour':
                start_date = end_date - timedelta(days=30)
            else:  # day
                start_date = end_date - timedelta(days=count * 2)
            
            # Fetch historical data
            candles = self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=start_date,
                to_date=end_date,
                interval=kite_timeframe
            )
            
            # Convert to our expected format
            candle_list = []
            for candle in candles[-count:]:  # Get last 'count' candles
                candle_list.append({
                    'timestamp': int(candle['date'].timestamp()),
                    'open': float(candle['open']),
                    'high': float(candle['high']),
                    'low': float(candle['low']),
                    'close': float(candle['close']),
                    'volume': int(candle['volume'])
                })
            
            return candle_list
            
        except Exception as e:
            self.logger.error(f"Error fetching candles for {symbol}: {e}")
            # Fall back to demo data on any error
            return self.get_demo_candles(symbol, timeframe, count)
    
    def get_market_status(self) -> Dict:
        """Get market status"""
        try:
            self._check_auth()
            self._rate_limit()
            
            # Get market status - this is a basic implementation
            # Kite doesn't have a direct market status API like Finnhub
            now = datetime.now()
            weekday = now.weekday()  # 0 = Monday, 6 = Sunday
            hour = now.hour
            
            # NSE trading hours: 9:15 AM to 3:30 PM, Monday to Friday
            if weekday < 5 and 9 <= hour < 15:  # Simplified check
                return {
                    'isOpen': True,
                    'session': 'market',
                    'timezone': 'Asia/Kolkata'
                }
            else:
                return {
                    'isOpen': False,
                    'session': 'closed',
                    'timezone': 'Asia/Kolkata'
                }
                
        except Exception as e:
            self.logger.error(f"Error getting market status: {e}")
            return {'isOpen': False, 'session': 'unknown'}
    
    def search_instruments(self, query: str, exchange: str = "NSE") -> List[Dict]:
        """
        Search for instruments by name or symbol
        
        Args:
            query: Search query
            exchange: Exchange to search in
            
        Returns:
            List of matching instruments
        """
        try:
            instruments = self.get_instruments(exchange)
            query_upper = query.upper()
            
            matches = []
            for instrument in instruments:
                if (query_upper in instrument['tradingsymbol'].upper() or 
                    query_upper in instrument['name'].upper()):
                    matches.append(instrument)
            
            return matches[:20]  # Return top 20 matches
            
        except Exception as e:
            self.logger.error(f"Error searching instruments: {e}")
            return []
    
    def get_indian_stocks_list(self) -> List[str]:
        """
        Get list of popular Indian stocks (NSE symbols)
        """
        return [
            'RELIANCE',   # Reliance Industries
            'TCS',        # Tata Consultancy Services
            'HDFCBANK',   # HDFC Bank
            'INFY',       # Infosys
            'ITC',        # ITC Limited
            'LT',         # Larsen & Toubro
            'SBIN',       # State Bank of India
            'BHARTIARTL', # Bharti Airtel
            'KOTAKBANK',  # Kotak Mahindra Bank
            'HINDUNILVR', # Hindustan Unilever
            'ICICIBANK',  # ICICI Bank
            'ASIANPAINT', # Asian Paints
            'MARUTI',     # Maruti Suzuki
            'BAJFINANCE', # Bajaj Finance
            'NESTLEIND',  # Nestle India
            'HCLTECH',    # HCL Technologies
            'WIPRO',      # Wipro
            'ULTRACEMCO', # UltraTech Cement
            'POWERGRID',  # Power Grid Corporation
            'NTPC'        # NTPC Limited
        ]
    
    def get_profile(self) -> Dict:
        """Get user profile"""
        try:
            if not self.access_token:
                return {}
            
            self._rate_limit()
            return self.kite.profile()
        except Exception as e:
            # Don't log profile errors as they're expected when not authenticated
            return {}
    
    def is_authenticated(self) -> bool:
        """Check if client is authenticated"""
        if not self.access_token:
            return False
        
        try:
            # Try to make a simple API call to verify authentication
            self.kite.profile()
            return True
        except Exception:
            # Authentication failed
            return False
    
    # Demo mode for testing without authentication
    def get_demo_quote(self, symbol: str) -> Dict:
        """Get demo quote data for testing"""
        import random
        
        base_price = {
            'RELIANCE': 2500,
            'TCS': 3500, 
            'HDFCBANK': 1600,
            'INFY': 1400,
            'ITC': 450
        }.get(symbol, 1000)
        
        change_percent = random.uniform(-3, 3)
        current_price = base_price * (1 + change_percent/100)
        
        return {
            'c': round(current_price, 2),
            'd': round(current_price - base_price, 2),
            'dp': round(change_percent, 2),
            'h': round(current_price * 1.02, 2),
            'l': round(current_price * 0.98, 2),
            'o': round(base_price, 2),
            'pc': round(base_price, 2),
            'v': random.randint(100000, 5000000),
            'symbol': symbol,
            'exchange': 'NSE'
        }
    
    def get_demo_candles(self, symbol: str, timeframe: str, count: int = 100) -> List[Dict]:
        """Get demo candle data for testing"""
        import random
        
        base_price = {
            'RELIANCE': 2500,
            'TCS': 3500,
            'HDFCBANK': 1600, 
            'INFY': 1400,
            'ITC': 450
        }.get(symbol, 1000)
        
        candles = []
        current_time = int(datetime.now().timestamp())
        
        # Generate candles going backwards
        for i in range(count):
            timestamp = current_time - (i * 300)  # 5 minute intervals
            
            # Random price movement
            price_change = random.uniform(-0.02, 0.02)
            open_price = base_price * (1 + price_change)
            
            high = open_price * (1 + random.uniform(0, 0.01))
            low = open_price * (1 - random.uniform(0, 0.01))
            close = open_price + random.uniform(-10, 10)
            
            candles.insert(0, {
                'timestamp': timestamp,
                'open': round(open_price, 2),
                'high': round(high, 2),
                'low': round(low, 2),
                'close': round(close, 2),
                'volume': random.randint(10000, 100000)
            })
            
            base_price = close  # Use close as next open
        
        return candles