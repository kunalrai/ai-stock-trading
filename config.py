"""
Configuration settings for the AI Stock Trading Dashboard
"""

import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-in-production'
    
    # Finnhub API Configuration
    FINNHUB_API_KEY = os.environ.get('FINNHUB_API_KEY')
    
    # Flask Configuration
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Rate Limiting
    RATELIMIT_STORAGE_URL = 'memory://'
    
    # Cache Configuration
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes
    
    # Technical Analysis Settings
    TECHNICAL_INDICATORS = {
        'ema_periods': [20, 50],
        'macd_params': {'fast': 12, 'slow': 26, 'signal': 9},
        'rsi_periods': [7, 14],
        'atr_periods': [3, 14],
        'bollinger_params': {'period': 20, 'std_dev': 2}
    }
    
    # Trading Signal Settings
    TRADING_SIGNALS = {
        'min_confidence': 60,
        'atr_multiplier_sl': 1.5,
        'atr_multiplier_tp': 2.5,
        'risk_reward_ratio': 1.67,
        'max_risk_percent': 2.0  # Maximum risk per trade
    }
    
    # Stock Scanner Settings
    SCANNER = {
        'max_workers': 5,
        'timeout_seconds': 30,
        'default_timeframe': '5',  # 5-minute candles
        'max_candles': 100
    }
    
    # Default Indian Stock Symbols (NSE)
    DEFAULT_INDIAN_STOCKS = [
        'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ITC.NS',
        'LT.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'KOTAKBANK.NS', 'HINDUNILVR.NS',
        'ICICIBANK.NS', 'ASIANPAINT.NS', 'MARUTI.NS', 'BAJFINANCE.NS',
        'NESTLEIND.NS', 'HCLTECH.NS', 'WIPRO.NS', 'ULTRACEMCO.NS',
        'POWERGRID.NS', 'NTPC.NS'
    ]

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    
class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    # Enhanced security for production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Rate limiting for production
    RATELIMIT_STORAGE_URL = 'redis://localhost:6379'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}