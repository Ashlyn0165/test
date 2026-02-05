/**
 * Frontend JavaScript for Stock Analysis App
 * 前端交互逻辑和图表绘制
 */

// 全局变量
let priceChartInstance = null;
let rsiChartInstance = null;
const API_BASE_URL = 'http://localhost:3006';

/**
 * 显示错误消息
 * @param {string} message - 错误消息
 */
function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = message;
    errorDiv.classList.add('active');
    
    // 5秒后自动隐藏
    setTimeout(() => {
        errorDiv.classList.remove('active');
    }, 5000);
}

/**
 * 显示/隐藏加载动画
 * @param {boolean} show - 是否显示
 */
function toggleLoading(show) {
    const loadingDiv = document.getElementById('loading');
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    if (show) {
        loadingDiv.classList.add('active');
        analyzeBtn.disabled = true;
    } else {
        loadingDiv.classList.remove('active');
        analyzeBtn.disabled = false;
    }
}

/**
 * 显示信息卡片
 * @param {Object} data - 股票数据
 */
function displayInfoCards(data) {
    const infoCardsDiv = document.getElementById('infoCards');
    const summary = data.data.summary;
    
    const cards = [
        {
            title: 'Current Price',
            value: `$${summary.currentPrice.toFixed(2)}`,
            change: null
        },
        {
            title: 'SMA 20',
            value: summary.currentSMA20 ? `$${summary.currentSMA20.toFixed(2)}` : 'N/A',
            change: summary.currentSMA20 ? getTrend(summary.currentPrice, summary.currentSMA20) : null
        },
        {
            title: 'SMA 50',
            value: summary.currentSMA50 ? `$${summary.currentSMA50.toFixed(2)}` : 'N/A',
            change: summary.currentSMA50 ? getTrend(summary.currentPrice, summary.currentSMA50) : null
        },
        {
            title: 'RSI (14)',
            value: summary.currentRSI ? summary.currentRSI.toFixed(2) : 'N/A',
            change: summary.currentRSI ? getRSISignal(summary.currentRSI) : null
        }
    ];
    
    infoCardsDiv.innerHTML = cards.map(card => `
        <div class="info-card">
            <h3>${card.title}</h3>
            <div class="value">${card.value}</div>
            ${card.change ? `<div class="change ${card.change.class}">${card.change.text}</div>` : ''}
        </div>
    `).join('');
}

/**
 * 判断价格趋势
 * @param {number} price - 当前价格
 * @param {number} sma - 移动平均线
 * @returns {Object} 趋势信息
 */
function getTrend(price, sma) {
    const diff = ((price - sma) / sma * 100).toFixed(2);
    if (price > sma) {
        return {
            class: 'positive',
            text: `↑ ${diff}% above`
        };
    } else {
        return {
            class: 'negative',
            text: `↓ ${Math.abs(diff)}% below`
        };
    }
}

/**
 * RSI 信号判断
 * @param {number} rsi - RSI 值
 * @returns {Object} 信号信息
 */
function getRSISignal(rsi) {
    if (rsi >= 70) {
        return {
            class: 'negative',
            text: 'Overbought'
        };
    } else if (rsi <= 30) {
        return {
            class: 'positive',
            text: 'Oversold'
        };
    } else {
        return {
            class: '',
            text: 'Neutral'
        };
    }
}

/**
 * 绘制价格和移动平均线图表
 * @param {Object} data - 股票数据
 */
function drawPriceChart(data) {
    const canvas = document.getElementById('priceCanvas');
    const ctx = canvas.getContext('2d');
    
    // 销毁旧图表
    if (priceChartInstance) {
        priceChartInstance.destroy();
    }
    
    const chartData = data.data;
    
    // 准备数据集
    const datasets = [
        {
            label: 'Price',
            data: chartData.prices,
            borderColor: 'rgb(30, 60, 114)',
            backgroundColor: 'rgba(30, 60, 114, 0.1)',
            borderWidth: 2,
            tension: 0.1,
            fill: true
        }
    ];
    
    // 添加 SMA20（从第20个数据点开始）
    if (chartData.sma20.values.length > 0) {
        const sma20Data = new Array(chartData.sma20.startIndex).fill(null).concat(chartData.sma20.values);
        datasets.push({
            label: 'SMA 20',
            data: sma20Data,
            borderColor: 'rgb(76, 175, 80)',
            borderWidth: 2,
            borderDash: [5, 5],
            tension: 0.1,
            fill: false,
            pointRadius: 0
        });
    }
    
    // 添加 SMA50（从第50个数据点开始）
    if (chartData.sma50.values.length > 0) {
        const sma50Data = new Array(chartData.sma50.startIndex).fill(null).concat(chartData.sma50.values);
        datasets.push({
            label: 'SMA 50',
            data: sma50Data,
            borderColor: 'rgb(255, 152, 0)',
            borderWidth: 2,
            borderDash: [10, 5],
            tension: 0.1,
            fill: false,
            pointRadius: 0
        });
    }
    
    // 创建图表
    priceChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartData.dates,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.parsed.y !== null) {
                                label += '$' + context.parsed.y.toFixed(2);
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45,
                        maxTicksLimit: 20
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Price ($)'
                    },
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    }
                }
            }
        }
    });
    
    document.getElementById('priceChart').classList.add('active');
}

/**
 * 绘制 RSI 图表
 * @param {Object} data - 股票数据
 */
function drawRSIChart(data) {
    const canvas = document.getElementById('rsiCanvas');
    const ctx = canvas.getContext('2d');
    
    // 销毁旧图表
    if (rsiChartInstance) {
        rsiChartInstance.destroy();
    }
    
    const chartData = data.data;
    
    // RSI 数据（从第15个数据点开始）
    const rsiData = new Array(chartData.rsi.startIndex).fill(null).concat(chartData.rsi.values);
    
    // 创建 RSI 图表
    rsiChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartData.dates,
            datasets: [
                {
                    label: 'RSI',
                    data: rsiData,
                    borderColor: 'rgb(156, 39, 176)',
                    backgroundColor: 'rgba(156, 39, 176, 0.1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'RSI: ' + context.parsed.y.toFixed(2);
                        }
                    }
                },
                annotation: {
                    annotations: {
                        line1: {
                            type: 'line',
                            yMin: 70,
                            yMax: 70,
                            borderColor: 'rgba(244, 67, 54, 0.5)',
                            borderWidth: 2,
                            borderDash: [5, 5],
                            label: {
                                content: 'Overbought (70)',
                                enabled: true
                            }
                        },
                        line2: {
                            type: 'line',
                            yMin: 30,
                            yMax: 30,
                            borderColor: 'rgba(76, 175, 80, 0.5)',
                            borderWidth: 2,
                            borderDash: [5, 5],
                            label: {
                                content: 'Oversold (30)',
                                enabled: true
                            }
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45,
                        maxTicksLimit: 20
                    }
                },
                y: {
                    display: true,
                    min: 0,
                    max: 100,
                    title: {
                        display: true,
                        text: 'RSI Value'
                    },
                    ticks: {
                        callback: function(value) {
                            return value;
                        }
                    }
                }
            }
        }
    });
    
    document.getElementById('rsiChart').classList.add('active');
}

/**
 * 分析股票
 */
async function analyzeStock() {
    // 获取股票代码
    const selectValue = document.getElementById('stockSelect').value;
    const customValue = document.getElementById('customSymbol').value.trim().toUpperCase();
    const symbol = customValue || selectValue;
    
    if (!symbol) {
        showError('Please select or enter a stock symbol');
        return;
    }
    
    // 隐藏错误和图表
    document.getElementById('error').classList.remove('active');
    document.getElementById('priceChart').classList.remove('active');
    document.getElementById('rsiChart').classList.remove('active');
    document.getElementById('infoCards').innerHTML = '';
    
    // 显示加载动画
    toggleLoading(true);
    
    try {
        // 调用 API
        const response = await fetch(`${API_BASE_URL}/api/stock/${symbol}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.message || 'Failed to fetch stock data');
        }
        
        // 显示数据
        displayInfoCards(data);
        drawPriceChart(data);
        drawRSIChart(data);
        
        // 显示缓存信息
        if (data.cached) {
            console.log('Data loaded from cache:', data.cacheTime);
        }
        
    } catch (error) {
        console.error('Error:', error);
        showError(error.message || 'Failed to fetch stock data. Please try again.');
    } finally {
        toggleLoading(false);
    }
}

/**
 * 快速分析（用于快捷按钮）
 * @param {string} symbol - 股票代码
 */
function quickAnalyze(symbol) {
    document.getElementById('customSymbol').value = '';
    document.getElementById('stockSelect').value = symbol;
    analyzeStock();
}

// 回车键支持
document.getElementById('customSymbol').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        analyzeStock();
    }
});

document.getElementById('stockSelect').addEventListener('change', function() {
    if (this.value) {
        document.getElementById('customSymbol').value = '';
    }
});
