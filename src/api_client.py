import os
import requests
import time
from datetime import datetime, timedelta
import finnhub
from typing import Dict, List, Optional

class FinnhubClient:
    """
    Finnhub API client for fetching Indian stock market data
    """
    
    def __init__(self):
        self.api_key = os.getenv('FINNHUB_API_KEY')
        if not self.api_key:
            raise ValueError("FINNHUB_API_KEY environment variable not set")
        
        self.client = finnhub.Client(api_key=self.api_key)
        self.base_url = "https://finnhub.io/api/v1"
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # 10 requests per second max
    
    def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()
    
    def get_quote(self, symbol: str) -> Dict:
        """
        Get real-time quote for a symbol
        For Indian stocks, use .NS suffix (e.g., RELIANCE.NS)
        """
        try:
            self._rate_limit()
            quote = self.client.quote(symbol)
            return quote
        except Exception as e:
            print(f"Error fetching quote for {symbol}: {e}")
            return {}
    
    def get_candles(self, symbol: str, resolution: str, count: int = 100) -> List[Dict]:
        """
        Get candlestick data
        
        Args:
            symbol: Stock symbol (e.g., RELIANCE.NS for Indian stocks)
            resolution: Resolution (1, 5, 15, 30, 60, D, W, M)
            count: Number of candles to fetch
        
        Returns:
            List of candle data with OHLCV
        """
        try:
            self._rate_limit()
            
            # Calculate time range
            end_time = int(datetime.now().timestamp())
            
            # Map resolution to seconds
            resolution_map = {
                '1': 60,      # 1 minute
                '5': 300,     # 5 minutes
                '15': 900,    # 15 minutes
                '30': 1800,   # 30 minutes
                '60': 3600,   # 1 hour
                '240': 14400, # 4 hours
                'D': 86400,   # 1 day
                'W': 604800,  # 1 week
                'M': 2592000  # 1 month (approximate)
            }
            
            interval_seconds = resolution_map.get(resolution, 300)
            start_time = end_time - (count * interval_seconds)
            
            # Fetch candles
            candles = self.client.stock_candles(
                symbol, 
                resolution, 
                start_time, 
                end_time
            )
            
            if candles.get('s') == 'ok':
                # Convert to list of dictionaries
                candle_list = []
                for i in range(len(candles['t'])):
                    candle_list.append({
                        'timestamp': candles['t'][i],
                        'open': candles['o'][i],
                        'high': candles['h'][i],
                        'low': candles['l'][i],
                        'close': candles['c'][i],
                        'volume': candles['v'][i]
                    })
                return candle_list
            else:
                print(f"No data available for {symbol}")
                return []
                
        except Exception as e:
            print(f"Error fetching candles for {symbol}: {e}")
            return []
    
    def get_company_profile(self, symbol: str) -> Dict:
        """Get company profile information"""
        try:
            self._rate_limit()
            profile = self.client.company_profile2(symbol=symbol)
            return profile
        except Exception as e:
            print(f"Error fetching company profile for {symbol}: {e}")
            return {}
    
    def get_news(self, symbol: str, count: int = 10) -> List[Dict]:
        """Get company news"""
        try:
            self._rate_limit()
            
            # Get news from last 7 days
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            
            news = self.client.company_news(
                symbol,
                _from=start_date.strftime('%Y-%m-%d'),
                to=end_date.strftime('%Y-%m-%d')
            )
            
            return news[:count] if news else []
            
        except Exception as e:
            print(f"Error fetching news for {symbol}: {e}")
            return []
    
    def get_market_status(self) -> Dict:
        """Get market status"""
        try:
            self._rate_limit()
            # Use NSE (National Stock Exchange) for Indian market
            status = self.client.market_status(exchange='NSE')
            return status
        except Exception as e:
            print(f"Error fetching market status: {e}")
            return {}
    
    def search_symbols(self, query: str) -> List[Dict]:
        """Search for symbols"""
        try:
            self._rate_limit()
            results = self.client.symbol_lookup(query)
            return results.get('result', [])
        except Exception as e:
            print(f"Error searching symbols: {e}")
            return []
    
    def get_indian_stocks_list(self) -> List[str]:
        """
        Get list of popular Indian stocks
        Returns NSE symbols with .NS suffix for Finnhub
        """
        return [
            'RELIANCE.NS',   # Reliance Industries
            'TCS.NS',        # Tata Consultancy Services
            'HDFCBANK.NS',   # HDFC Bank
            'INFY.NS',       # Infosys
            'ITC.NS',        # ITC Limited
            'LT.NS',         # Larsen & Toubro
            'SBIN.NS',       # State Bank of India
            'BHARTIARTL.NS', # Bharti Airtel
            'KOTAKBANK.NS',  # Kotak Mahindra Bank
            'HINDUNILVR.NS', # Hindustan Unilever
            'ICICIBANK.NS',  # ICICI Bank
            'ASIANPAINT.NS', # Asian Paints
            'MARUTI.NS',     # Maruti Suzuki
            'BAJFINANCE.NS', # Bajaj Finance
            'NESTLEIND.NS',  # Nestle India
            'HCLTECH.NS',    # HCL Technologies
            'WIPRO.NS',      # Wipro
            'ULTRACEMCO.NS', # UltraTech Cement
            'POWERGRID.NS',  # Power Grid Corporation
            'NTPC.NS'        # NTPC Limited
        ]