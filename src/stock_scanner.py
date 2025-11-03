import time
from typing import Dict, List
from concurrent.futures import ThreadPoolExecutor, as_completed

class StockScanner:
    """
    Stock scanner for finding trading opportunities across multiple stocks
    """
    
    def __init__(self):
        self.indian_stocks = [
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
    
    def scan_stocks(self, finnhub_client, technical_analysis, trading_signals, 
                   symbols: List[str] = None, max_workers: int = 5) -> List[Dict]:
        """
        Scan multiple stocks for trading opportunities
        
        Args:
            finnhub_client: Finnhub API client
            technical_analysis: Technical analysis module
            trading_signals: Trading signals module
            symbols: List of symbols to scan (default: Indian stocks)
            max_workers: Maximum concurrent threads
            
        Returns:
            List of dictionaries with stock analysis results
        """
        if symbols is None:
            symbols = self.indian_stocks
        
        results = []
        
        # Use ThreadPoolExecutor for concurrent processing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit tasks
            future_to_symbol = {
                executor.submit(
                    self._analyze_single_stock, 
                    symbol, 
                    finnhub_client, 
                    technical_analysis, 
                    trading_signals
                ): symbol for symbol in symbols
            }
            
            # Collect results
            for future in as_completed(future_to_symbol):
                symbol = future_to_symbol[future]
                try:
                    result = future.result(timeout=30)  # 30 second timeout
                    if result:
                        results.append(result)
                except Exception as e:
                    print(f"Error analyzing {symbol}: {e}")
                    continue
        
        # Sort by confidence score (descending)
        results.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        
        return results
    
    def _analyze_single_stock(self, symbol: str, finnhub_client, 
                            technical_analysis, trading_signals) -> Dict:
        """
        Analyze a single stock
        
        Returns:
            Dictionary with analysis results or None if error
        """
        try:
            # Get quote data
            quote_data = finnhub_client.get_quote(symbol)
            if not quote_data:
                return None
            
            # Get candle data (5-minute, last 100 periods)
            candle_data = finnhub_client.get_candles(symbol, '5', 100)
            if not candle_data or len(candle_data) < 50:
                return None
            
            # Convert to DataFrame-like structure
            import pandas as pd
            df = pd.DataFrame(candle_data)
            
            # Calculate technical indicators
            indicators = technical_analysis.calculate_all_indicators(df)
            if not indicators:
                return None
            
            # Generate trading signals
            signals = trading_signals.generate_signals(indicators)
            
            # Get company profile (if available)
            try:
                profile = finnhub_client.get_company_profile(symbol)
                company_name = profile.get('name', symbol)
            except:
                company_name = symbol
            
            # Compile result
            result = {
                'symbol': symbol,
                'company_name': company_name,
                'current_price': quote_data.get('c', 0),
                'change': quote_data.get('d', 0),
                'change_percent': quote_data.get('dp', 0),
                'volume': quote_data.get('v', 0),
                'signal': signals.get('signal', 'FLAT'),
                'confidence': signals.get('confidence', 0),
                'entry_price': signals.get('entry_price', 0),
                'stop_loss': signals.get('stop_loss', 0),
                'take_profit': signals.get('take_profit', 0),
                'risk_reward_ratio': signals.get('risk_reward_ratio', 0),
                'reason': signals.get('reason', ''),
                'current_ema_20': indicators.get('current_ema_20', 0),
                'current_macd': indicators.get('current_macd', 0),
                'current_rsi_7': indicators.get('current_rsi_7', 50),
                'current_rsi_14': indicators.get('current_rsi_14', 50),
                'current_volume': indicators.get('current_volume', 0),
                'avg_volume': indicators.get('avg_volume', 1),
                'volume_ratio': indicators.get('current_volume', 0) / indicators.get('avg_volume', 1) if indicators.get('avg_volume', 1) > 0 else 0,
                'timestamp': signals.get('timestamp', '')
            }
            
            return result
            
        except Exception as e:
            print(f"Error analyzing {symbol}: {e}")
            return None
    
    def filter_signals(self, results: List[Dict], 
                      min_confidence: float = 70,
                      signal_types: List[str] = None,
                      min_rr_ratio: float = 1.5,
                      min_volume: int = 0,
                      volume_ratio: float = 1.0) -> List[Dict]:
        """
        Filter scan results based on criteria
        
        Args:
            results: List of scan results
            min_confidence: Minimum confidence score
            signal_types: List of signal types to include (['LONG', 'SHORT'])
            min_rr_ratio: Minimum risk/reward ratio
            min_volume: Minimum absolute volume
            volume_ratio: Minimum volume ratio (current/average)
            
        Returns:
            Filtered list of results
        """
        if signal_types is None:
            signal_types = ['LONG', 'SHORT']
        
        filtered = []
        
        for result in results:
            # Check confidence
            if result.get('confidence', 0) < min_confidence:
                continue
            
            # Check signal type
            if result.get('signal') not in signal_types:
                continue
            
            # Check risk/reward ratio
            if result.get('risk_reward_ratio', 0) < min_rr_ratio:
                continue
            
            # Check volume filters
            current_volume = result.get('current_volume', 0)
            avg_volume = result.get('avg_volume', 1)
            
            # Minimum absolute volume check
            if current_volume < min_volume:
                continue
            
            # Volume ratio check (current volume vs average)
            if current_volume / avg_volume < volume_ratio:
                continue
            
            filtered.append(result)
        
        return filtered
    
    def get_top_opportunities(self, results: List[Dict], 
                            count: int = 10) -> List[Dict]:
        """
        Get top trading opportunities
        
        Args:
            results: List of scan results
            count: Number of top opportunities to return
            
        Returns:
            Top opportunities sorted by confidence
        """
        # Filter out FLAT signals
        opportunities = [r for r in results if r.get('signal') in ['LONG', 'SHORT']]
        
        # Sort by confidence and risk/reward ratio
        opportunities.sort(
            key=lambda x: (x.get('confidence', 0), x.get('risk_reward_ratio', 0)), 
            reverse=True
        )
        
        return opportunities[:count]
    
    def get_sector_summary(self, results: List[Dict]) -> Dict:
        """
        Get summary by sector (basic implementation)
        
        Returns:
            Dictionary with sector-wise summary
        """
        # Basic sector classification (can be enhanced)
        sector_map = {
            'RELIANCE.NS': 'Energy',
            'TCS.NS': 'Technology',
            'HDFCBANK.NS': 'Banking',
            'INFY.NS': 'Technology',
            'ITC.NS': 'Consumer Goods',
            'LT.NS': 'Industrial',
            'SBIN.NS': 'Banking',
            'BHARTIARTL.NS': 'Telecom',
            'KOTAKBANK.NS': 'Banking',
            'HINDUNILVR.NS': 'Consumer Goods',
            'ICICIBANK.NS': 'Banking',
            'ASIANPAINT.NS': 'Consumer Goods',
            'MARUTI.NS': 'Automotive',
            'BAJFINANCE.NS': 'Financial Services',
            'NESTLEIND.NS': 'Consumer Goods',
            'HCLTECH.NS': 'Technology',
            'WIPRO.NS': 'Technology',
            'ULTRACEMCO.NS': 'Materials',
            'POWERGRID.NS': 'Utilities',
            'NTPC.NS': 'Utilities'
        }
        
        sector_summary = {}
        
        for result in results:
            symbol = result.get('symbol', '')
            sector = sector_map.get(symbol, 'Other')
            
            if sector not in sector_summary:
                sector_summary[sector] = {
                    'count': 0,
                    'long_signals': 0,
                    'short_signals': 0,
                    'avg_confidence': 0,
                    'symbols': []
                }
            
            sector_data = sector_summary[sector]
            sector_data['count'] += 1
            sector_data['symbols'].append(symbol)
            
            signal = result.get('signal', 'FLAT')
            if signal == 'LONG':
                sector_data['long_signals'] += 1
            elif signal == 'SHORT':
                sector_data['short_signals'] += 1
            
            # Update average confidence
            current_avg = sector_data['avg_confidence']
            new_confidence = result.get('confidence', 0)
            sector_data['avg_confidence'] = (current_avg * (sector_data['count'] - 1) + new_confidence) / sector_data['count']
        
        return sector_summary