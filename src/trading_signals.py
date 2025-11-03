import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional

class TradingSignals:
    """
    Trading signal generation based on technical indicators
    Implements Entry, Take Profit (TP), and Stop Loss (SL) calculations
    Based on the provided data analysis
    """
    
    def __init__(self):
        # Configuration parameters
        self.min_confidence = 60  # Minimum confidence for signals
        self.atr_multiplier_sl = 1.5  # ATR multiplier for stop loss
        self.atr_multiplier_tp = 2.5  # ATR multiplier for take profit
        self.risk_reward_ratio = 1.67  # Minimum risk/reward ratio
    
    def calculate_confidence_score(self, indicators: Dict) -> float:
        """
        Calculate confidence score based on multiple indicators
        
        Based on your data:
        - Current price: 110236.5
        - EMA20: 110187.564 (price above EMA - bullish)
        - MACD: 33.907 (positive - bullish)
        - RSI(7): 60.921 (above 50 but not overbought - bullish)
        """
        confidence = 0
        max_confidence = 100
        
        try:
            current_price = indicators.get('current_price', 0)
            current_ema_20 = indicators.get('current_ema_20', 0)
            current_ema_50 = indicators.get('current_ema_50', 0)
            current_macd = indicators.get('current_macd', 0)
            current_rsi_7 = indicators.get('current_rsi_7', 50)
            current_rsi_14 = indicators.get('current_rsi_14', 50)
            
            # EMA Trend Analysis (30 points max)
            if current_price > current_ema_20 > current_ema_50:
                confidence += 30  # Strong bullish trend
            elif current_price > current_ema_20:
                confidence += 20  # Moderate bullish
            elif current_price < current_ema_20 < current_ema_50:
                confidence += 30  # Strong bearish trend (for short signals)
            elif current_price < current_ema_20:
                confidence += 20  # Moderate bearish
            else:
                confidence += 10  # Sideways
            
            # MACD Analysis (25 points max)
            if current_macd > 0:
                if current_macd > 30:  # Strong positive momentum
                    confidence += 25
                else:
                    confidence += 15
            else:
                if current_macd < -30:  # Strong negative momentum
                    confidence += 25  # Good for short signals
                else:
                    confidence += 10
            
            # RSI Analysis (25 points max)
            if 30 < current_rsi_7 < 70:  # Not oversold/overbought
                confidence += 15
            if 40 < current_rsi_14 < 60:  # Neutral zone
                confidence += 10
            
            # Volume Analysis (20 points max)
            current_volume = indicators.get('current_volume', 0)
            avg_volume = indicators.get('avg_volume', 1)
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 0
            
            if volume_ratio > 2.0:  # Very high volume (200%+)
                confidence += 20
            elif volume_ratio > 1.5:  # High volume (150%+)
                confidence += 15
            elif volume_ratio > 1.2:  # Above average volume (120%+)
                confidence += 10
            elif volume_ratio > 0.8:  # Normal volume (80%+)
                confidence += 5
            # Below 80% of average volume gets 0 points
            
            return min(confidence, max_confidence)
            
        except Exception as e:
            print(f"Error calculating confidence: {e}")
            return 0
    
    def determine_signal_type(self, indicators: Dict) -> str:
        """
        Determine if signal is LONG, SHORT, or FLAT
        
        Based on your data analysis:
        - Price above EMA20 + positive MACD + RSI in good range = LONG
        - Price below EMA20 + negative MACD + RSI in oversold = SHORT
        - Otherwise = FLAT
        """
        try:
            current_price = indicators.get('current_price', 0)
            current_ema_20 = indicators.get('current_ema_20', 0)
            current_ema_50 = indicators.get('current_ema_50', 0)
            current_macd = indicators.get('current_macd', 0)
            current_rsi_7 = indicators.get('current_rsi_7', 50)
            current_rsi_14 = indicators.get('current_rsi_14', 50)
            
            # Long Signal Conditions
            long_conditions = [
                current_price > current_ema_20,  # Price above short-term EMA
                current_macd > 0,  # Positive momentum
                current_rsi_7 > 45,  # Not oversold
                current_rsi_7 < 75,  # Not overbought
                current_rsi_14 > 40,  # Confirming trend
                current_rsi_14 < 70   # Not overbought
            ]
            
            # Short Signal Conditions
            short_conditions = [
                current_price < current_ema_20,  # Price below short-term EMA
                current_macd < 0,  # Negative momentum
                current_rsi_7 < 55,  # Not overbought
                current_rsi_7 > 25,  # Not oversold
                current_rsi_14 < 60,  # Confirming trend
                current_rsi_14 > 30   # Not oversold
            ]
            
            long_score = sum(long_conditions)
            short_score = sum(short_conditions)
            
            if long_score >= 4:  # At least 4/6 conditions met
                return 'LONG'
            elif short_score >= 4:
                return 'SHORT'
            else:
                return 'FLAT'
                
        except Exception as e:
            print(f"Error determining signal type: {e}")
            return 'FLAT'
    
    def calculate_entry_price(self, indicators: Dict, signal_type: str) -> float:
        """
        Calculate optimal entry price
        
        Entry Strategy:
        - LONG: Current price or slight pullback to EMA20
        - SHORT: Current price or bounce to EMA20
        """
        try:
            current_price = indicators.get('current_price', 0)
            current_ema_20 = indicators.get('current_ema_20', 0)
            
            if signal_type == 'LONG':
                # Enter at current price or wait for pullback to EMA20
                return min(current_price, current_ema_20 * 1.001)  # Small buffer above EMA20
            
            elif signal_type == 'SHORT':
                # Enter at current price or wait for bounce to EMA20
                return max(current_price, current_ema_20 * 0.999)  # Small buffer below EMA20
            
            else:
                return current_price
                
        except Exception as e:
            print(f"Error calculating entry price: {e}")
            return indicators.get('current_price', 0)
    
    def calculate_stop_loss(self, indicators: Dict, signal_type: str, 
                          entry_price: float) -> float:
        """
        Calculate Stop Loss based on ATR and support/resistance
        
        SL Strategy:
        - LONG: Entry - (ATR * multiplier) or below recent swing low
        - SHORT: Entry + (ATR * multiplier) or above recent swing high
        """
        try:
            current_atr_14 = indicators.get('current_atr_14', 0)
            current_atr_3 = indicators.get('current_atr_3', 0)
            
            # Use 3-period ATR for shorter-term volatility
            atr = current_atr_3 if current_atr_3 > 0 else current_atr_14
            
            if atr <= 0:
                # Fallback: use percentage-based SL
                atr = entry_price * 0.002  # 0.2% as fallback
            
            if signal_type == 'LONG':
                stop_loss = entry_price - (atr * self.atr_multiplier_sl)
                
                # Additional check: don't place SL too close
                min_sl_distance = entry_price * 0.005  # 0.5% minimum distance
                if entry_price - stop_loss < min_sl_distance:
                    stop_loss = entry_price - min_sl_distance
                
            elif signal_type == 'SHORT':
                stop_loss = entry_price + (atr * self.atr_multiplier_sl)
                
                # Additional check: don't place SL too close
                min_sl_distance = entry_price * 0.005  # 0.5% minimum distance
                if stop_loss - entry_price < min_sl_distance:
                    stop_loss = entry_price + min_sl_distance
            
            else:
                stop_loss = entry_price  # No position, no stop loss
            
            return round(stop_loss, 2)
            
        except Exception as e:
            print(f"Error calculating stop loss: {e}")
            return entry_price
    
    def calculate_take_profit(self, indicators: Dict, signal_type: str, 
                            entry_price: float, stop_loss: float) -> float:
        """
        Calculate Take Profit based on risk/reward ratio and resistance levels
        
        TP Strategy:
        - Minimum risk/reward ratio of 1.67:1
        - Consider resistance/support levels
        - Use ATR for dynamic TP levels
        """
        try:
            current_atr_14 = indicators.get('current_atr_14', 0)
            current_atr_3 = indicators.get('current_atr_3', 0)
            
            # Use 14-period ATR for longer-term targets
            atr = current_atr_14 if current_atr_14 > 0 else current_atr_3
            
            if atr <= 0:
                # Fallback: use percentage-based TP
                atr = entry_price * 0.003  # 0.3% as fallback
            
            # Calculate minimum TP based on risk/reward ratio
            risk = abs(entry_price - stop_loss)
            min_reward = risk * self.risk_reward_ratio
            
            if signal_type == 'LONG':
                # ATR-based TP
                atr_tp = entry_price + (atr * self.atr_multiplier_tp)
                
                # Risk/reward based TP
                rr_tp = entry_price + min_reward
                
                # Use the higher of the two for better R:R
                take_profit = max(atr_tp, rr_tp)
                
            elif signal_type == 'SHORT':
                # ATR-based TP
                atr_tp = entry_price - (atr * self.atr_multiplier_tp)
                
                # Risk/reward based TP
                rr_tp = entry_price - min_reward
                
                # Use the lower of the two for better R:R
                take_profit = min(atr_tp, rr_tp)
            
            else:
                take_profit = entry_price  # No position, no take profit
            
            return round(take_profit, 2)
            
        except Exception as e:
            print(f"Error calculating take profit: {e}")
            return entry_price
    
    def calculate_position_size(self, account_balance: float, risk_percent: float, 
                              entry_price: float, stop_loss: float) -> Dict:
        """
        Calculate position size based on risk management
        
        Args:
            account_balance: Total account balance
            risk_percent: Risk percentage per trade (e.g., 1.0 for 1%)
            entry_price: Entry price
            stop_loss: Stop loss price
            
        Returns:
            Dictionary with position size details
        """
        try:
            risk_amount = account_balance * (risk_percent / 100)
            price_difference = abs(entry_price - stop_loss)
            
            if price_difference == 0:
                return {'shares': 0, 'risk_amount': 0, 'position_value': 0}
            
            shares = int(risk_amount / price_difference)
            position_value = shares * entry_price
            actual_risk = shares * price_difference
            
            return {
                'shares': shares,
                'risk_amount': actual_risk,
                'position_value': position_value,
                'risk_percent_actual': (actual_risk / account_balance) * 100
            }
            
        except Exception as e:
            print(f"Error calculating position size: {e}")
            return {'shares': 0, 'risk_amount': 0, 'position_value': 0}
    
    def generate_signals(self, indicators: Dict) -> Dict:
        """
        Main function to generate complete trading signals
        
        Returns comprehensive signal with entry, TP, SL, and confidence
        """
        try:
            # Calculate confidence score
            confidence = self.calculate_confidence_score(indicators)
            
            # Determine signal type
            signal_type = self.determine_signal_type(indicators)
            
            # Only generate signals if confidence is above minimum
            if confidence < self.min_confidence:
                return {
                    'signal': 'FLAT',
                    'confidence': confidence,
                    'entry_price': indicators.get('current_price', 0),
                    'stop_loss': 0,
                    'take_profit': 0,
                    'risk_reward_ratio': 0,
                    'reason': 'Low confidence signal'
                }
            
            # Calculate prices
            entry_price = self.calculate_entry_price(indicators, signal_type)
            stop_loss = self.calculate_stop_loss(indicators, signal_type, entry_price)
            take_profit = self.calculate_take_profit(indicators, signal_type, entry_price, stop_loss)
            
            # Calculate risk/reward ratio
            risk = abs(entry_price - stop_loss)
            reward = abs(take_profit - entry_price)
            rr_ratio = reward / risk if risk > 0 else 0
            
            # Generate reason
            reason = self._generate_signal_reason(indicators, signal_type, confidence)
            
            return {
                'signal': signal_type,
                'confidence': round(confidence, 2),
                'entry_price': entry_price,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'risk_reward_ratio': round(rr_ratio, 2),
                'reason': reason,
                'timestamp': pd.Timestamp.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error generating signals: {e}")
            return {
                'signal': 'ERROR',
                'confidence': 0,
                'entry_price': 0,
                'stop_loss': 0,
                'take_profit': 0,
                'risk_reward_ratio': 0,
                'reason': f'Error: {str(e)}'
            }
    
    def _generate_signal_reason(self, indicators: Dict, signal_type: str, 
                              confidence: float) -> str:
        """Generate human-readable reason for the signal"""
        try:
            current_price = indicators.get('current_price', 0)
            current_ema_20 = indicators.get('current_ema_20', 0)
            current_macd = indicators.get('current_macd', 0)
            current_rsi_7 = indicators.get('current_rsi_7', 50)
            
            reason_parts = []
            
            if signal_type == 'LONG':
                reason_parts.append(f"LONG signal:")
                if current_price > current_ema_20:
                    reason_parts.append(f"Price ({current_price:.2f}) above EMA20 ({current_ema_20:.2f})")
                if current_macd > 0:
                    reason_parts.append(f"MACD positive ({current_macd:.2f})")
                if 45 < current_rsi_7 < 75:
                    reason_parts.append(f"RSI in good range ({current_rsi_7:.1f})")
            
            elif signal_type == 'SHORT':
                reason_parts.append(f"SHORT signal:")
                if current_price < current_ema_20:
                    reason_parts.append(f"Price ({current_price:.2f}) below EMA20 ({current_ema_20:.2f})")
                if current_macd < 0:
                    reason_parts.append(f"MACD negative ({current_macd:.2f})")
                if 25 < current_rsi_7 < 55:
                    reason_parts.append(f"RSI in good range ({current_rsi_7:.1f})")
            
            else:
                reason_parts.append("FLAT - No clear trend or low confidence")
            
            reason_parts.append(f"Confidence: {confidence:.1f}%")
            
            return " | ".join(reason_parts)
            
        except Exception as e:
            return f"Signal generated with {confidence:.1f}% confidence"