# AI Stock Trading Dashboard - Indian Market

A comprehensive Python Flask application for analyzing Indian stock market data using Finnhub API. Features real-time technical analysis, trading signal generation with Entry/Take Profit/Stop Loss calculations, and automated stock scanning.

## 🚀 Features

### Technical Analysis
- **EMA (Exponential Moving Average)**: 20-period and 50-period
- **MACD (Moving Average Convergence Divergence)**: 12, 26, 9 parameters
- **RSI (Relative Strength Index)**: 7-period and 14-period
- **ATR (Average True Range)**: 3-period and 14-period for volatility
- **Volume Analysis**: Current vs Average volume comparison

### Trading Signal Generation
- **Signal Types**: LONG, SHORT, FLAT based on multiple indicators
- **Confidence Scoring**: 0-100% based on technical confluence
- **Entry Price Calculation**: Optimal entry based on current price and EMA levels
- **Stop Loss Formula**: ATR-based with minimum distance protection
- **Take Profit Formula**: Risk/Reward ratio optimization (1.67:1 minimum)

### Dashboard Features
- Real-time stock analysis
- Multi-stock scanner for Indian markets (NSE)
- Interactive charts and visualizations
- Confidence-based filtering
- Top trading opportunities ranking

## 📊 Trading Signal Formulas

### Based on Your Provided Data Analysis

**Sample Data Used for Formula Development:**
- Current Price: ₹110,236.5
- EMA20: ₹110,187.564
- MACD: 33.907
- RSI (7-period): 60.921

### Signal Generation Logic

#### LONG Signal Conditions
```python
long_conditions = [
    current_price > current_ema_20,  # Price above short-term EMA
    current_macd > 0,               # Positive momentum
    45 < current_rsi_7 < 75,        # RSI in good range (not oversold/overbought)
    40 < current_rsi_14 < 70        # Confirming trend
]
# Signal: LONG if >= 4/6 conditions met
```

#### SHORT Signal Conditions
```python
short_conditions = [
    current_price < current_ema_20,  # Price below short-term EMA
    current_macd < 0,               # Negative momentum
    25 < current_rsi_7 < 55,        # RSI in good range
    30 < current_rsi_14 < 60        # Confirming trend
]
# Signal: SHORT if >= 4/6 conditions met
```

### Entry, Stop Loss, and Take Profit Formulas

#### Entry Price Calculation
```python
# LONG Entry
entry_long = min(current_price, ema_20 * 1.001)  # Current price or slight pullback

# SHORT Entry  
entry_short = max(current_price, ema_20 * 0.999)  # Current price or bounce
```

#### Stop Loss Calculation
```python
# Using ATR-based approach
atr_multiplier = 1.5

# LONG Stop Loss
stop_loss_long = entry_price - (atr_14 * atr_multiplier)

# SHORT Stop Loss
stop_loss_short = entry_price + (atr_14 * atr_multiplier)

# Minimum distance protection (0.5%)
min_sl_distance = entry_price * 0.005
```

#### Take Profit Calculation
```python
# Risk/Reward ratio approach
risk_reward_ratio = 1.67
risk = abs(entry_price - stop_loss)
min_reward = risk * risk_reward_ratio

# LONG Take Profit
atr_tp_long = entry_price + (atr_14 * 2.5)
rr_tp_long = entry_price + min_reward
take_profit_long = max(atr_tp_long, rr_tp_long)

# SHORT Take Profit
atr_tp_short = entry_price - (atr_14 * 2.5)
rr_tp_short = entry_price - min_reward
take_profit_short = min(atr_tp_short, rr_tp_short)
```

### Confidence Score Formula
```python
confidence_score = (
    trend_score (30 points) +      # EMA alignment
    momentum_score (25 points) +   # MACD analysis
    rsi_score (25 points) +        # RSI positioning
    volume_score (20 points)       # Volume confirmation
)
# Maximum: 100 points
# Minimum for signal: 60 points
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Finnhub API key (free at https://finnhub.io/)

### Step 1: Clone and Setup
```bash
cd C:\apps\repo\ai-stock-trading

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure API Key
Edit `.env` file:
```
FINNHUB_API_KEY=your_actual_finnhub_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
```

Get your free API key at: https://finnhub.io/register

### Step 3: Run the Application
```bash
python app.py
```

Open your browser to: http://localhost:5000

## 📈 Usage Guide

### Single Stock Analysis
1. Enter stock symbol (e.g., `RELIANCE.NS` for NSE stocks)
2. Click "Analyze" or press Enter
3. View technical indicators and trading signals
4. Review Entry, Stop Loss, and Take Profit levels

### Stock Scanner
1. Click "Scan All Indian Stocks" 
2. Wait for analysis of 20+ major Indian stocks
3. Filter by confidence level and signal type
4. Review "Top Opportunities" panel for best trades
5. Click on any stock to view detailed analysis

### Indian Stock Symbols Format
Use `.NS` suffix for NSE (National Stock Exchange) stocks:
- `RELIANCE.NS` - Reliance Industries
- `TCS.NS` - Tata Consultancy Services  
- `HDFCBANK.NS` - HDFC Bank
- `INFY.NS` - Infosys
- `ITC.NS` - ITC Limited

## 🔧 Configuration Options

### Risk Management Settings
In `src/trading_signals.py`:
```python
self.min_confidence = 60        # Minimum confidence for signals
self.atr_multiplier_sl = 1.5    # ATR multiplier for stop loss
self.atr_multiplier_tp = 2.5    # ATR multiplier for take profit  
self.risk_reward_ratio = 1.67   # Minimum risk/reward ratio
```

### Technical Analysis Periods
In `src/technical_indicators.py`:
- EMA periods: 20, 50
- MACD parameters: 12, 26, 9
- RSI periods: 7, 14
- ATR periods: 3, 14

## 📊 API Endpoints

### GET /api/stock/{symbol}
Returns complete analysis for a single stock:
```json
{
  "symbol": "RELIANCE.NS",
  "current_price": 2456.78,
  "change_percent": 1.23,
  "indicators": {...},
  "signals": {
    "signal": "LONG",
    "confidence": 78.5,
    "entry_price": 2456.78,
    "stop_loss": 2420.45,
    "take_profit": 2520.30,
    "risk_reward_ratio": 1.75
  }
}
```

### GET /api/scan
Scans multiple stocks and returns ranked opportunities:
```json
{
  "results": [
    {
      "symbol": "TCS.NS",
      "signal": "LONG", 
      "confidence": 82.3,
      "entry_price": 3456.78,
      "stop_loss": 3420.45,
      "take_profit": 3520.30,
      "risk_reward_ratio": 1.85
    }
  ]
}
```

## 🎯 Signal Interpretation

### Confidence Levels
- **75-100%**: High confidence (Green) - Strong signal
- **50-74%**: Medium confidence (Yellow) - Moderate signal  
- **0-49%**: Low confidence (Red) - Weak signal

### Signal Meanings
- **LONG**: Buy signal - Price expected to rise
- **SHORT**: Sell signal - Price expected to fall
- **FLAT**: No clear direction - Stay out of market

## ⚠️ Risk Disclaimer

This application is for educational and analysis purposes only. 

**Important Notes:**
- Always conduct your own research
- Past performance doesn't guarantee future results
- Consider consulting with financial advisors
- Never risk more than you can afford to lose
- The Indian stock market can be highly volatile

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

This project is open source and available under the MIT License.

---

**Happy Trading! 📈**