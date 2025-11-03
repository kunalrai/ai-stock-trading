import pandas as pd
import numpy as np
from typing import Dict, List, Tuple

class TechnicalAnalysis:
    """
    Technical analysis indicators calculation
    Based on the provided trading data and formulas
    """
    
    def __init__(self):
        pass
    
    def calculate_ema(self, data: List[float], period: int) -> List[float]:
        """
        Calculate Exponential Moving Average
        
        Args:
            data: List of prices
            period: EMA period
            
        Returns:
            List of EMA values
        """
        if len(data) < period:
            return [np.nan] * len(data)
        
        # Convert to pandas Series for easier calculation
        series = pd.Series(data)
        ema = series.ewm(span=period, adjust=False).mean()
        return ema.tolist()
    
    def calculate_sma(self, data: List[float], period: int) -> List[float]:
        """Calculate Simple Moving Average"""
        if len(data) < period:
            return [np.nan] * len(data)
        
        sma = []
        for i in range(len(data)):
            if i < period - 1:
                sma.append(np.nan)
            else:
                sma.append(np.mean(data[i - period + 1:i + 1]))
        
        return sma
    
    def calculate_macd(self, data: List[float], fast_period: int = 12, 
                      slow_period: int = 26, signal_period: int = 9) -> Dict:
        """
        Calculate MACD (Moving Average Convergence Divergence)
        
        Returns:
            Dictionary with macd_line, signal_line, histogram
        """
        if len(data) < slow_period:
            return {
                'macd_line': [np.nan] * len(data),
                'signal_line': [np.nan] * len(data),
                'histogram': [np.nan] * len(data)
            }
        
        # Calculate EMAs
        ema_fast = self.calculate_ema(data, fast_period)
        ema_slow = self.calculate_ema(data, slow_period)
        
        # MACD line = EMA(12) - EMA(26)
        macd_line = [fast - slow if not (pd.isna(fast) or pd.isna(slow)) 
                    else np.nan for fast, slow in zip(ema_fast, ema_slow)]
        
        # Signal line = EMA of MACD line
        valid_macd = [x for x in macd_line if not pd.isna(x)]
        if len(valid_macd) >= signal_period:
            signal_line = self.calculate_ema(macd_line, signal_period)
        else:
            signal_line = [np.nan] * len(data)
        
        # Histogram = MACD - Signal
        histogram = [macd - signal if not (pd.isna(macd) or pd.isna(signal)) 
                    else np.nan for macd, signal in zip(macd_line, signal_line)]
        
        return {
            'macd_line': macd_line,
            'signal_line': signal_line,
            'histogram': histogram
        }
    
    def calculate_rsi(self, data: List[float], period: int = 14) -> List[float]:
        """
        Calculate RSI (Relative Strength Index)
        
        Args:
            data: List of prices
            period: RSI period (default 14)
            
        Returns:
            List of RSI values
        """
        if len(data) < period + 1:
            return [np.nan] * len(data)
        
        # Calculate price changes
        changes = [data[i] - data[i-1] for i in range(1, len(data))]
        
        # Separate gains and losses
        gains = [change if change > 0 else 0 for change in changes]
        losses = [-change if change < 0 else 0 for change in changes]
        
        rsi_values = [np.nan]  # First value is NaN
        
        # Calculate first RSI using simple average
        if len(gains) >= period:
            avg_gain = np.mean(gains[:period])
            avg_loss = np.mean(losses[:period])
            
            if avg_loss == 0:
                rsi_values.append(100)
            else:
                rs = avg_gain / avg_loss
                rsi_values.append(100 - (100 / (1 + rs)))
            
            # Calculate subsequent RSI using smoothed averages
            for i in range(period, len(gains)):
                avg_gain = (avg_gain * (period - 1) + gains[i]) / period
                avg_loss = (avg_loss * (period - 1) + losses[i]) / period
                
                if avg_loss == 0:
                    rsi_values.append(100)
                else:
                    rs = avg_gain / avg_loss
                    rsi_values.append(100 - (100 / (1 + rs)))
        
        # Pad with NaN to match input length
        while len(rsi_values) < len(data):
            rsi_values.append(np.nan)
        
        return rsi_values
    
    def calculate_atr(self, high: List[float], low: List[float], 
                     close: List[float], period: int = 14) -> List[float]:
        """
        Calculate ATR (Average True Range)
        """
        if len(high) < period + 1:
            return [np.nan] * len(high)
        
        true_ranges = [np.nan]  # First value is NaN
        
        for i in range(1, len(high)):
            tr1 = high[i] - low[i]
            tr2 = abs(high[i] - close[i-1])
            tr3 = abs(low[i] - close[i-1])
            true_range = max(tr1, tr2, tr3)
            true_ranges.append(true_range)
        
        # Calculate ATR using EMA
        atr = self.calculate_ema(true_ranges, period)
        return atr
    
    def calculate_bollinger_bands(self, data: List[float], period: int = 20, 
                                 std_dev: float = 2) -> Dict:
        """Calculate Bollinger Bands"""
        if len(data) < period:
            return {
                'upper': [np.nan] * len(data),
                'middle': [np.nan] * len(data),
                'lower': [np.nan] * len(data)
            }
        
        sma = self.calculate_sma(data, period)
        
        upper = []
        lower = []
        
        for i in range(len(data)):
            if i < period - 1:
                upper.append(np.nan)
                lower.append(np.nan)
            else:
                std = np.std(data[i - period + 1:i + 1])
                upper.append(sma[i] + (std_dev * std))
                lower.append(sma[i] - (std_dev * std))
        
        return {
            'upper': upper,
            'middle': sma,
            'lower': lower
        }
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> Dict:
        """
        Calculate all technical indicators for a dataframe
        
        Args:
            df: DataFrame with columns: open, high, low, close, volume
            
        Returns:
            Dictionary with all calculated indicators
        """
        if df.empty or len(df) < 50:
            return {}
        
        # Extract price data
        closes = df['close'].tolist()
        highs = df['high'].tolist()
        lows = df['low'].tolist()
        volumes = df['volume'].tolist()
        
        # Calculate mid prices (for your specific use case)
        mid_prices = [(h + l) / 2 for h, l in zip(highs, lows)]
        
        # Calculate all indicators
        indicators = {
            # Current values (latest)
            'current_price': closes[-1] if closes else 0,
            'current_mid_price': mid_prices[-1] if mid_prices else 0,
            
            # Moving Averages
            'ema_20': self.calculate_ema(closes, 20),
            'ema_50': self.calculate_ema(closes, 50),
            'sma_20': self.calculate_sma(closes, 20),
            'sma_50': self.calculate_sma(closes, 50),
            
            # EMA for mid prices (as per your data)
            'ema_20_mid': self.calculate_ema(mid_prices, 20),
            
            # MACD
            'macd': self.calculate_macd(closes),
            'macd_mid': self.calculate_macd(mid_prices),  # MACD on mid prices
            
            # RSI
            'rsi_7': self.calculate_rsi(closes, 7),
            'rsi_14': self.calculate_rsi(closes, 14),
            'rsi_7_mid': self.calculate_rsi(mid_prices, 7),  # RSI on mid prices
            'rsi_14_mid': self.calculate_rsi(mid_prices, 14),
            
            # ATR
            'atr_3': self.calculate_atr(highs, lows, closes, 3),
            'atr_14': self.calculate_atr(highs, lows, closes, 14),
            
            # Bollinger Bands
            'bb': self.calculate_bollinger_bands(closes, 20, 2),
            
            # Volume indicators
            'avg_volume': np.mean(volumes[-20:]) if len(volumes) >= 20 else np.mean(volumes),
            'current_volume': volumes[-1] if volumes else 0,
            
            # Recent price arrays (last 10 values for context)
            'recent_mid_prices': mid_prices[-10:],
            'recent_closes': closes[-10:],
            'recent_ema_20': self.calculate_ema(closes, 20)[-10:],
            'recent_macd': self.calculate_macd(closes)['macd_line'][-10:],
            'recent_rsi_7': self.calculate_rsi(closes, 7)[-10:],
            'recent_rsi_14': self.calculate_rsi(closes, 14)[-10:],
        }
        
        # Add current indicator values
        indicators['current_ema_20'] = indicators['ema_20'][-1] if indicators['ema_20'] else 0
        indicators['current_ema_50'] = indicators['ema_50'][-1] if indicators['ema_50'] else 0
        indicators['current_macd'] = indicators['macd']['macd_line'][-1] if indicators['macd']['macd_line'] else 0
        indicators['current_rsi_7'] = indicators['rsi_7'][-1] if indicators['rsi_7'] else 0
        indicators['current_rsi_14'] = indicators['rsi_14'][-1] if indicators['rsi_14'] else 0
        indicators['current_atr_3'] = indicators['atr_3'][-1] if indicators['atr_3'] else 0
        indicators['current_atr_14'] = indicators['atr_14'][-1] if indicators['atr_14'] else 0
        
        return indicators
    
    def get_trend_direction(self, ema_20: float, ema_50: float, 
                          current_price: float) -> str:
        """Determine trend direction"""
        if pd.isna(ema_20) or pd.isna(ema_50):
            return 'UNKNOWN'
        
        if current_price > ema_20 > ema_50:
            return 'BULLISH'
        elif current_price < ema_20 < ema_50:
            return 'BEARISH'
        else:
            return 'SIDEWAYS'
    
    def calculate_support_resistance(self, highs: List[float], 
                                   lows: List[float], window: int = 20) -> Dict:
        """Calculate support and resistance levels"""
        if len(highs) < window or len(lows) < window:
            return {'support': 0, 'resistance': 0}
        
        recent_highs = highs[-window:]
        recent_lows = lows[-window:]
        
        resistance = max(recent_highs)
        support = min(recent_lows)
        
        return {
            'support': support,
            'resistance': resistance
        }