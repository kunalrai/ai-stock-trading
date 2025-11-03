// Dashboard JavaScript
class StockDashboard {
    constructor() {
        this.currentSymbol = '';
        this.scanResults = [];
        this.priceChart = null;
        this.loadingModal = null;
        
        this.init();
    }
    
    init() {
        // Initialize Bootstrap modal
        this.loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
        
        // Set up event listeners
        this.setupEventListeners();
        
        // Initialize range displays
        this.updateConfidenceDisplay();
        this.updateVolumeRatioDisplay();
        
        // Load initial data
        this.checkMarketStatus();
        this.checkKiteStatus();
        
        // Auto-refresh every 30 seconds
        setInterval(() => {
            if (this.currentSymbol) {
                this.analyzeStock(this.currentSymbol, false);
            }
        }, 30000);
    }
    
    setupEventListeners() {
        // Confidence range slider
        const confidenceRange = document.getElementById('confidenceRange');
        confidenceRange.addEventListener('input', () => {
            this.updateConfidenceDisplay();
            this.filterResults();
        });
        
        // Volume ratio range slider
        const volumeRatioRange = document.getElementById('volumeRatioRange');
        volumeRatioRange.addEventListener('input', () => {
            this.updateVolumeRatioDisplay();
            this.filterResults();
        });
        
        // Volume input
        const minVolumeInput = document.getElementById('minVolumeInput');
        minVolumeInput.addEventListener('input', () => {
            this.filterResults();
        });
        
        // Signal filter
        const signalFilter = document.getElementById('signalFilter');
        signalFilter.addEventListener('change', () => {
            this.filterResults();
        });
        
        // Enter key for symbol input
        const symbolInput = document.getElementById('symbol-input');
        symbolInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.analyzeStock();
            }
        });
    }
    
    updateConfidenceDisplay() {
        const range = document.getElementById('confidenceRange');
        const value = document.getElementById('confidenceValue');
        value.textContent = range.value + '%';
    }
    
    updateVolumeRatioDisplay() {
        const range = document.getElementById('volumeRatioRange');
        const value = document.getElementById('volumeRatioValue');
        value.textContent = range.value + 'x';
    }
    
    showLoading(message = 'Loading...') {
        document.getElementById('loading-text').textContent = message;
        this.loadingModal.show();
    }
    
    hideLoading() {
        this.loadingModal.hide();
    }
    
    async checkMarketStatus() {
        try {
            // This is a placeholder - you can implement actual market status check
            const statusElement = document.getElementById('status-text');
            const now = new Date();
            const hours = now.getHours();
            
            // Simple market hours check (9:15 AM to 3:30 PM IST)
            if (hours >= 9 && hours < 15) {
                statusElement.textContent = 'Open';
                statusElement.previousElementSibling.className = 'fas fa-circle text-success me-1';
            } else {
                statusElement.textContent = 'Closed';
                statusElement.previousElementSibling.className = 'fas fa-circle text-danger me-1';
            }
        } catch (error) {
            console.error('Error checking market status:', error);
        }
    }
    
    async checkKiteStatus() {
        try {
            const response = await fetch('/api/kite/status');
            const data = await response.json();
            
            const statusElement = document.getElementById('kite-status-text');
            const authButton = document.getElementById('kite-auth-btn');
            
            if (data.available) {
                if (data.authenticated) {
                    statusElement.textContent = `Connected (${data.user_name || data.user_id})`;
                    statusElement.previousElementSibling.className = 'fas fa-plug text-success me-1';
                    authButton.style.display = 'none';
                } else {
                    statusElement.textContent = 'Not Connected';
                    statusElement.previousElementSibling.className = 'fas fa-plug text-warning me-1';
                    authButton.style.display = 'block';
                    authButton.setAttribute('data-login-url', data.login_url);
                }
            } else {
                statusElement.textContent = 'Not Available';
                statusElement.previousElementSibling.className = 'fas fa-plug text-danger me-1';
                authButton.style.display = 'none';
            }
        } catch (error) {
            console.error('Error checking Kite status:', error);
            const statusElement = document.getElementById('kite-status-text');
            statusElement.textContent = 'Error';
        }
    }
    
    async analyzeStock(symbol = null, showLoader = true) {
        try {
            const symbolInput = document.getElementById('symbol-input');
            const stockSymbol = symbol || symbolInput.value.trim().toUpperCase();
            
            if (!stockSymbol) {
                this.showAlert('Please enter a stock symbol', 'warning');
                return;
            }
            
            if (showLoader) {
                this.showLoading(`Analyzing ${stockSymbol}...`);
            }
            
            const response = await fetch(`/api/stock/${stockSymbol}`);
            const data = await response.json();
            
            if (response.ok) {
                this.displayStockAnalysis(data);
                this.currentSymbol = stockSymbol;
                symbolInput.value = stockSymbol;
            } else {
                this.showAlert(data.error || 'Error fetching stock data', 'danger');
            }
            
        } catch (error) {
            console.error('Error analyzing stock:', error);
            this.showAlert('Network error occurred', 'danger');
        } finally {
            if (showLoader) {
                this.hideLoading();
            }
        }
    }
    
    displayStockAnalysis(data) {
        // Update header
        document.getElementById('current-symbol').textContent = data.symbol;
        document.getElementById('current-price').textContent = `₹${data.current_price.toFixed(2)}`;
        
        // Update price change
        const changeElement = document.getElementById('price-change');
        const changePercent = data.change_percent || 0;
        changeElement.textContent = `${changePercent > 0 ? '+' : ''}${changePercent.toFixed(2)}%`;
        changeElement.className = `badge fs-6 ${changePercent > 0 ? 'bg-success' : changePercent < 0 ? 'bg-danger' : 'bg-secondary'}`;
        
        // Display trading signal
        this.displayTradingSignal(data.signals);
        
        // Display technical indicators
        this.displayTechnicalIndicators(data.indicators);
        
        // Update chart
        this.updatePriceChart(data);
    }
    
    displayTradingSignal(signals) {
        const signalElement = document.getElementById('trading-signal');
        
        if (!signals || signals.signal === 'FLAT') {
            signalElement.classList.add('d-none');
            return;
        }
        
        signalElement.classList.remove('d-none');
        
        // Set alert class based on signal type
        signalElement.className = 'alert';
        if (signals.signal === 'LONG') {
            signalElement.classList.add('signal-long');
        } else if (signals.signal === 'SHORT') {
            signalElement.classList.add('signal-short');
        } else {
            signalElement.classList.add('signal-flat');
        }
        
        // Update signal content
        document.getElementById('signal-type').textContent = signals.signal;
        document.getElementById('signal-reason').textContent = signals.reason || '';
        
        // Update confidence badge
        const confidenceBadge = document.getElementById('confidence-badge');
        confidenceBadge.textContent = `${signals.confidence}%`;
        confidenceBadge.className = `badge ms-2 ${this.getConfidenceClass(signals.confidence)}`;
        
        // Update prices
        document.getElementById('entry-price').textContent = `₹${signals.entry_price.toFixed(2)}`;
        document.getElementById('stop-loss').textContent = `₹${signals.stop_loss.toFixed(2)}`;
        document.getElementById('take-profit').textContent = `₹${signals.take_profit.toFixed(2)}`;
        document.getElementById('risk-reward').textContent = `1:${signals.risk_reward_ratio.toFixed(2)}`;
    }
    
    displayTechnicalIndicators(indicators) {
        const tableBody = document.getElementById('indicators-table');
        
        if (!indicators) {
            tableBody.innerHTML = '<tr><td colspan="2">No indicator data available</td></tr>';
            return;
        }
        
        const indicatorData = [
            { label: 'EMA 20', value: indicators.current_ema_20, format: 'price' },
            { label: 'EMA 50', value: indicators.current_ema_50, format: 'price' },
            { label: 'MACD', value: indicators.current_macd, format: 'decimal' },
            { label: 'RSI (7)', value: indicators.current_rsi_7, format: 'percent' },
            { label: 'RSI (14)', value: indicators.current_rsi_14, format: 'percent' },
            { label: 'ATR (14)', value: indicators.current_atr_14, format: 'decimal' }
        ];
        
        tableBody.innerHTML = indicatorData.map(item => {
            const formattedValue = this.formatIndicatorValue(item.value, item.format);
            const colorClass = this.getIndicatorColorClass(item.label, item.value, indicators);
            
            return `
                <tr>
                    <td>${item.label}</td>
                    <td class="${colorClass}">${formattedValue}</td>
                </tr>
            `;
        }).join('');
    }
    
    formatIndicatorValue(value, format) {
        if (value == null || isNaN(value)) return '-';
        
        switch (format) {
            case 'price':
                return `₹${value.toFixed(2)}`;
            case 'percent':
                return `${value.toFixed(1)}`;
            case 'decimal':
                return value.toFixed(3);
            default:
                return value.toString();
        }
    }
    
    getIndicatorColorClass(label, value, indicators) {
        const currentPrice = indicators.current_price || 0;
        
        switch (label) {
            case 'EMA 20':
            case 'EMA 50':
                return currentPrice > value ? 'indicator-bullish' : 'indicator-bearish';
            case 'MACD':
                return value > 0 ? 'indicator-bullish' : 'indicator-bearish';
            case 'RSI (7)':
            case 'RSI (14)':
                if (value > 70) return 'indicator-bearish'; // Overbought
                if (value < 30) return 'indicator-bullish'; // Oversold
                return 'indicator-neutral';
            default:
                return 'indicator-neutral';
        }
    }
    
    getConfidenceClass(confidence) {
        if (confidence >= 75) return 'confidence-high';
        if (confidence >= 50) return 'confidence-medium';
        return 'confidence-low';
    }
    
    updatePriceChart(data) {
        const ctx = document.getElementById('price-chart').getContext('2d');
        
        // Destroy existing chart
        if (this.priceChart) {
            this.priceChart.destroy();
        }
        
        // Create simple price chart with recent data
        const recentPrices = data.indicators?.recent_closes || [data.current_price];
        const labels = recentPrices.map((_, i) => `${i + 1}`);
        
        this.priceChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Price',
                    data: recentPrices,
                    borderColor: '#007bff',
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,
                        grid: {
                            color: 'rgba(0,0,0,0.1)'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                },
                elements: {
                    point: {
                        radius: 3,
                        hoverRadius: 6
                    }
                }
            }
        });
    }
    
    async scanAllStocks() {
        try {
            this.showLoading('Scanning all Indian stocks...');
            
            // Get filter parameters
            const minConfidence = document.getElementById('confidenceRange').value;
            const volumeRatio = document.getElementById('volumeRatioRange').value;
            const minVolume = document.getElementById('minVolumeInput').value || 0;
            const signalType = document.getElementById('signalFilter').value;
            
            // Build query parameters
            const params = new URLSearchParams({
                min_confidence: minConfidence,
                volume_ratio: volumeRatio,
                min_volume: minVolume,
                signal_type: signalType
            });
            
            const response = await fetch(`/api/scan?${params}`);
            const data = await response.json();
            
            if (response.ok) {
                this.scanResults = data.results || [];
                this.displayScanResults();
                this.updateTopOpportunities();
                
                const totalScanned = data.total_scanned || this.scanResults.length;
                const filteredCount = data.filtered_count || this.scanResults.length;
                
                this.showAlert(
                    `Scanned ${totalScanned} stocks, found ${filteredCount} opportunities`, 
                    'success'
                );
            } else {
                this.showAlert(data.error || 'Error scanning stocks', 'danger');
            }
            
        } catch (error) {
            console.error('Error scanning stocks:', error);
            this.showAlert('Network error occurred during scan', 'danger');
        } finally {
            this.hideLoading();
        }
    }
    
    displayScanResults() {
        const tableBody = document.getElementById('scan-results-table');
        const countElement = document.getElementById('scan-count');
        
        countElement.textContent = `${this.scanResults.length} stocks scanned`;
        
        if (this.scanResults.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="10" class="text-center">No results available</td></tr>';
            return;
        }
        
        // Filter results
        const filteredResults = this.getFilteredResults();
        
        tableBody.innerHTML = filteredResults.map(stock => {
            const changeClass = stock.change_percent > 0 ? 'price-up' : 
                               stock.change_percent < 0 ? 'price-down' : 'price-neutral';
            
            const signalClass = stock.signal === 'LONG' ? 'badge bg-success' :
                               stock.signal === 'SHORT' ? 'badge bg-danger' : 'badge bg-secondary';
            
            const confidenceClass = this.getConfidenceClass(stock.confidence);
            
            // Format volume
            const volumeRatio = stock.volume_ratio || 0;
            const volumeClass = volumeRatio > 1.5 ? 'text-success fw-bold' : 
                               volumeRatio > 1.0 ? 'text-warning' : 'text-muted';
            const volumeText = volumeRatio > 0 ? `${volumeRatio.toFixed(1)}x` : '-';
            
            return `
                <tr>
                    <td><strong>${stock.symbol}</strong></td>
                    <td>₹${stock.current_price.toFixed(2)}</td>
                    <td class="${changeClass}">${stock.change_percent > 0 ? '+' : ''}${stock.change_percent.toFixed(2)}%</td>
                    <td class="${volumeClass}" title="Volume Ratio vs Average">${volumeText}</td>
                    <td><span class="${signalClass}">${stock.signal}</span></td>
                    <td><span class="badge ${confidenceClass}">${stock.confidence}%</span></td>
                    <td>₹${stock.entry_price.toFixed(2)}</td>
                    <td>₹${stock.stop_loss.toFixed(2)}</td>
                    <td>₹${stock.take_profit.toFixed(2)}</td>
                    <td>1:${stock.risk_reward_ratio.toFixed(2)}</td>
                    <td>
                        <button class="btn btn-sm btn-outline-primary" onclick="dashboard.analyzeStock('${stock.symbol}')">
                            <i class="fas fa-eye"></i>
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    }
    
    filterResults() {
        // Trigger a new scan with updated filters
        if (this.scanResults.length > 0) {
            this.scanAllStocks();
        }
    }
    
    updateTopOpportunities() {
        const container = document.getElementById('top-opportunities');
        
        // Get top 5 opportunities (highest confidence with good R:R)
        const topOpportunities = this.scanResults
            .filter(stock => stock.signal !== 'FLAT')
            .sort((a, b) => {
                // Sort by confidence first, then by R:R ratio
                if (Math.abs(a.confidence - b.confidence) > 5) {
                    return b.confidence - a.confidence;
                }
                return b.risk_reward_ratio - a.risk_reward_ratio;
            })
            .slice(0, 5);
        
        if (topOpportunities.length === 0) {
            container.innerHTML = '<div class="p-3 text-center text-muted">No opportunities found</div>';
            return;
        }
        
        container.innerHTML = topOpportunities.map(stock => {
            const signalClass = stock.signal === 'LONG' ? 'text-success' : 'text-danger';
            const confidenceClass = this.getConfidenceClass(stock.confidence);
            
            return `
                <div class="opportunity-item d-flex align-items-center" onclick="dashboard.analyzeStock('${stock.symbol}')">
                    <div class="flex-grow-1">
                        <div class="opportunity-symbol">${stock.symbol}</div>
                        <small class="text-muted">${stock.signal} • R:R 1:${stock.risk_reward_ratio.toFixed(2)}</small>
                    </div>
                    <div class="opportunity-confidence">
                        <span class="badge ${confidenceClass}">${stock.confidence}%</span>
                    </div>
                </div>
            `;
        }).join('');
    }
    
    showAlert(message, type = 'info') {
        // Create and show a temporary alert
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alertDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Global functions
function analyzeStock() {
    dashboard.analyzeStock();
}

function scanAllStocks() {
    dashboard.scanAllStocks();
}

function handleKiteAuth() {
    const authButton = document.getElementById('kite-auth-btn');
    const loginUrl = authButton.getAttribute('data-login-url');
    
    if (loginUrl) {
        // Open Kite login in new window
        const popup = window.open(loginUrl, 'kite-login', 'width=600,height=700');
        
        // Check for successful authentication
        const checkAuth = setInterval(() => {
            try {
                if (popup.closed) {
                    clearInterval(checkAuth);
                    // Refresh Kite status
                    dashboard.checkKiteStatus();
                }
            } catch (e) {
                // Cross-origin error when popup navigates
            }
        }, 1000);
        
        dashboard.showAlert('Please complete Kite authentication in the popup window', 'info');
    }
}

// Initialize dashboard when page loads
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new StockDashboard();
});

// Auto-refresh page data every 5 minutes
setInterval(() => {
    if (dashboard) {
        dashboard.checkMarketStatus();
        dashboard.checkKiteStatus();
    }
}, 300000);