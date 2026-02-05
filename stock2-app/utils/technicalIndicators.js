/**
 * Technical Indicators Calculator
 * 技术指标计算模块：SMA（简单移动平均线）和 RSI（相对强弱指标）
 */

/**
 * 计算简单移动平均线 (Simple Moving Average)
 * @param {Array<number>} prices - 价格数组
 * @param {number} period - 计算周期（天数）
 * @returns {Array<number>} SMA 数组
 */
function calculateSMA(prices, period) {
    if (!prices || prices.length < period) {
        return [];
    }

    const sma = [];
    
    // 从第 period 个数据开始计算
    for (let i = period - 1; i < prices.length; i++) {
        let sum = 0;
        // 计算最近 period 天的平均值
        for (let j = 0; j < period; j++) {
            sum += prices[i - j];
        }
        sma.push(sum / period);
    }
    
    return sma;
}

/**
 * 计算相对强弱指标 (Relative Strength Index)
 * RSI = 100 - (100 / (1 + RS))
 * RS = 平均涨幅 / 平均跌幅
 * @param {Array<number>} prices - 价格数组
 * @param {number} period - 计算周期（默认14天）
 * @returns {Array<number>} RSI 数组
 */
function calculateRSI(prices, period = 14) {
    if (!prices || prices.length < period + 1) {
        return [];
    }

    const rsi = [];
    const gains = [];
    const losses = [];

    // 计算每日涨跌
    for (let i = 1; i < prices.length; i++) {
        const change = prices[i] - prices[i - 1];
        gains.push(change > 0 ? change : 0);
        losses.push(change < 0 ? Math.abs(change) : 0);
    }

    // 计算第一个 RSI（使用简单平均）
    let avgGain = gains.slice(0, period).reduce((a, b) => a + b, 0) / period;
    let avgLoss = losses.slice(0, period).reduce((a, b) => a + b, 0) / period;
    
    let rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
    rsi.push(100 - (100 / (1 + rs)));

    // 使用 Wilder 平滑方法计算后续 RSI
    for (let i = period; i < gains.length; i++) {
        avgGain = (avgGain * (period - 1) + gains[i]) / period;
        avgLoss = (avgLoss * (period - 1) + losses[i]) / period;
        
        rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
        rsi.push(100 - (100 / (1 + rs)));
    }

    return rsi;
}

/**
 * 格式化技术指标数据
 * @param {Array} timeSeriesData - 时间序列数据
 * @returns {Object} 包含价格和技术指标的对象
 */
function calculateIndicators(timeSeriesData) {
    // 按日期排序（从旧到新）
    const sortedData = Object.entries(timeSeriesData)
        .sort(([dateA], [dateB]) => new Date(dateA) - new Date(dateB));

    // 提取收盘价
    const dates = sortedData.map(([date]) => date);
    const prices = sortedData.map(([, data]) => parseFloat(data['4. close']));

    // 计算技术指标
    const sma20 = calculateSMA(prices, 20);
    const sma50 = calculateSMA(prices, 50);
    const rsi = calculateRSI(prices, 14);

    // 返回格式化数据
    return {
        dates: dates,
        prices: prices,
        sma20: {
            values: sma20,
            startIndex: 19 // SMA20 从第20个数据点开始
        },
        sma50: {
            values: sma50,
            startIndex: 49 // SMA50 从第50个数据点开始
        },
        rsi: {
            values: rsi,
            startIndex: 14 // RSI 从第15个数据点开始
        },
        summary: {
            currentPrice: prices[prices.length - 1],
            currentSMA20: sma20[sma20.length - 1] || null,
            currentSMA50: sma50[sma50.length - 1] || null,
            currentRSI: rsi[rsi.length - 1] || null,
            dataPoints: prices.length
        }
    };
}

module.exports = {
    calculateSMA,
    calculateRSI,
    calculateIndicators
};
