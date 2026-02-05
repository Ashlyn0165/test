/**
 * Stock Analysis Application Server
 * 股票分析应用主服务器
 * 运行端口：3006
 */

const express = require('express');
const cors = require('cors');
const axios = require('axios');
const NodeCache = require('node-cache');
const logger = require('./config/logger');
const { calculateIndicators } = require('./utils/technicalIndicators');
const path = require('path');
const fs = require('fs');

// 初始化 Express 应用
const app = express();
const PORT = process.env.PORT || 3006;

// Alpha Vantage API 配置
const ALPHA_VANTAGE_API_KEY = process.env.ALPHA_VANTAGE_API_KEY || 'demo';
const ALPHA_VANTAGE_BASE_URL = 'https://www.alphavantage.co/query';
const REQUEST_DELAY = parseInt(process.env.REQUEST_DELAY || '13') * 1000; // 转换为毫秒

// 初始化缓存 (TTL: 1小时 = 3600秒)
const cache = new NodeCache({ stdTTL: parseInt(process.env.CACHE_TTL || '3600') });

// 请求限流：记录上次请求时间
let lastRequestTime = 0;

// 中间件配置
app.use(cors()); // 允许跨域请求
app.use(express.json()); // 解析 JSON 请求体
app.use(express.static('public')); // 提供静态文件服务

// 确保日志目录存在
const logsDir = path.join(__dirname, 'logs');
if (!fs.existsSync(logsDir)) {
    fs.mkdirSync(logsDir, { recursive: true });
}

/**
 * 健康检查接口
 * GET /health
 */
app.get('/health', (req, res) => {
    const health = {
        status: 'OK',
        timestamp: new Date().toISOString(),
        uptime: process.uptime(),
        cache: {
            keys: cache.keys().length,
            stats: cache.getStats()
        }
    };
    logger.info('Health check performed');
    res.json(health);
});

/**
 * 验证股票代码有效性
 * @param {string} symbol - 股票代码
 * @returns {boolean} 是否有效
 */
function validateStockSymbol(symbol) {
    // 股票代码：1-5个字母，可能包含点号
    const symbolRegex = /^[A-Z]{1,5}(\.[A-Z]{1,2})?$/;
    return symbolRegex.test(symbol.toUpperCase());
}

/**
 * 实现请求延迟（适配 API 限流）
 * 免费版：5次/分钟，需要至少间隔 12 秒
 */
async function enforceRateLimit() {
    const now = Date.now();
    const timeSinceLastRequest = now - lastRequestTime;
    
    if (timeSinceLastRequest < REQUEST_DELAY) {
        const waitTime = REQUEST_DELAY - timeSinceLastRequest;
        logger.debug(`Rate limiting: waiting ${waitTime}ms`);
        await new Promise(resolve => setTimeout(resolve, waitTime));
    }
    
    lastRequestTime = Date.now();
}

/**
 * 从 Alpha Vantage 获取股票数据
 * @param {string} symbol - 股票代码
 * @returns {Promise<Object>} 股票数据
 */
async function fetchStockData(symbol) {
    try {
        // 强制执行请求延迟
        await enforceRateLimit();

        const url = `${ALPHA_VANTAGE_BASE_URL}?function=TIME_SERIES_DAILY&symbol=${symbol}&apikey=${ALPHA_VANTAGE_API_KEY}&outputsize=full`;
        
        logger.info(`Fetching data for ${symbol} from Alpha Vantage`);
        
        const response = await axios.get(url, {
            timeout: 10000 // 10秒超时
        });

        // 检查 API 返回的错误
        if (response.data['Error Message']) {
            throw new Error('Invalid stock symbol or API error');
        }

        if (response.data['Note']) {
            // API 限流警告
            throw new Error('API_RATE_LIMIT');
        }

        if (!response.data['Time Series (Daily)']) {
            throw new Error('No data available for this symbol');
        }

        return response.data;
        
    } catch (error) {
        if (error.message === 'API_RATE_LIMIT') {
            logger.warn('API rate limit reached');
            throw { status: 429, message: 'API rate limit exceeded. Please try again later.' };
        }
        
        if (error.response && error.response.status === 429) {
            logger.warn('HTTP 429: Rate limit exceeded');
            throw { status: 429, message: 'Too many requests. Please try again later.' };
        }
        
        logger.error(`Error fetching data for ${symbol}: ${error.message}`);
        throw error;
    }
}

/**
 * 主要 API 接口：获取股票数据和技术指标
 * GET /api/stock/:symbol
 * 
 * 功能：
 * 1. 验证股票代码
 * 2. 检查缓存
 * 3. 调用 Alpha Vantage API
 * 4. 计算技术指标（SMA20, SMA50, RSI）
 * 5. 缓存结果
 * 
 * @param {string} symbol - 股票代码（路径参数）
 * @returns {Object} 股票数据和技术指标
 */
app.get('/api/stock/:symbol', async (req, res) => {
    try {
        const symbol = req.params.symbol.toUpperCase();
        
        // 1. 验证股票代码
        if (!validateStockSymbol(symbol)) {
            logger.warn(`Invalid stock symbol: ${symbol}`);
            return res.status(400).json({
                error: 'Invalid stock symbol',
                message: 'Stock symbol must be 1-5 uppercase letters (e.g., AAPL, MSFT)'
            });
        }

        logger.info(`Request received for stock: ${symbol}`);

        // 2. 检查缓存
        const cachedData = cache.get(symbol);
        if (cachedData) {
            logger.info(`Returning cached data for ${symbol}`);
            return res.json({
                ...cachedData,
                cached: true,
                cacheTime: new Date(cachedData.timestamp).toISOString()
            });
        }

        // 3. 从 API 获取数据
        const stockData = await fetchStockData(symbol);
        const timeSeries = stockData['Time Series (Daily)'];
        const metaData = stockData['Meta Data'];

        // 4. 计算技术指标
        const indicators = calculateIndicators(timeSeries);

        // 5. 构建响应数据
        const responseData = {
            symbol: symbol,
            companyName: metaData['2. Symbol'],
            lastRefreshed: metaData['3. Last Refreshed'],
            timestamp: Date.now(),
            data: indicators,
            cached: false
        };

        // 6. 缓存结果
        cache.set(symbol, responseData);
        logger.info(`Data for ${symbol} cached successfully`);

        res.json(responseData);

    } catch (error) {
        // 错误处理
        if (error.status === 429) {
            return res.status(429).json({
                error: 'Rate Limit Exceeded',
                message: error.message,
                retryAfter: REQUEST_DELAY / 1000
            });
        }

        logger.error(`Error in /api/stock/${req.params.symbol}:`, error);

        res.status(error.response?.status || 500).json({
            error: 'Server Error',
            message: error.message || 'Failed to fetch stock data'
        });
    }
});

/**
 * 获取缓存统计信息
 * GET /api/cache/stats
 */
app.get('/api/cache/stats', (req, res) => {
    res.json({
        cachedSymbols: cache.keys(),
        stats: cache.getStats()
    });
});

/**
 * 清除特定股票的缓存
 * DELETE /api/cache/:symbol
 */
app.delete('/api/cache/:symbol', (req, res) => {
    const symbol = req.params.symbol.toUpperCase();
    const deleted = cache.del(symbol);
    
    if (deleted) {
        logger.info(`Cache cleared for ${symbol}`);
        res.json({ message: `Cache cleared for ${symbol}` });
    } else {
        res.status(404).json({ message: `No cache found for ${symbol}` });
    }
});

/**
 * 清除所有缓存
 * DELETE /api/cache
 */
app.delete('/api/cache', (req, res) => {
    cache.flushAll();
    logger.info('All cache cleared');
    res.json({ message: 'All cache cleared' });
});

/**
 * API 文档接口
 * GET /api/docs
 */
app.get('/api/docs', (req, res) => {
    res.json({
        version: '1.0.0',
        endpoints: [
            {
                method: 'GET',
                path: '/health',
                description: '健康检查接口',
                response: 'Server health status'
            },
            {
                method: 'GET',
                path: '/api/stock/:symbol',
                description: '获取股票数据和技术指标',
                parameters: {
                    symbol: 'Stock symbol (e.g., AAPL, MSFT)'
                },
                response: 'Stock data with SMA20, SMA50, and RSI indicators'
            },
            {
                method: 'GET',
                path: '/api/cache/stats',
                description: '获取缓存统计信息',
                response: 'Cache statistics'
            },
            {
                method: 'DELETE',
                path: '/api/cache/:symbol',
                description: '清除特定股票的缓存',
                parameters: {
                    symbol: 'Stock symbol'
                }
            },
            {
                method: 'DELETE',
                path: '/api/cache',
                description: '清除所有缓存'
            }
        ],
        technicalIndicators: {
            SMA20: '20日简单移动平均线',
            SMA50: '50日简单移动平均线',
            RSI: '相对强弱指标 (14日周期)'
        },
        rateLimit: {
            requestDelay: `${REQUEST_DELAY / 1000} seconds`,
            reason: 'Alpha Vantage free tier: 5 requests/minute'
        }
    });
});

// 404 处理
app.use((req, res) => {
    res.status(404).json({
        error: 'Not Found',
        message: 'The requested resource was not found'
    });
});

// 全局错误处理
app.use((err, req, res, next) => {
    logger.error('Unhandled error:', err);
    res.status(500).json({
        error: 'Internal Server Error',
        message: err.message
    });
});

// 启动服务器
app.listen(PORT, () => {
    logger.info(`Stock Analysis Server started on port ${PORT}`);
    logger.info(`API Key: ${ALPHA_VANTAGE_API_KEY === 'demo' ? 'Using demo key' : 'Custom key configured'}`);
    logger.info(`Request delay: ${REQUEST_DELAY / 1000} seconds`);
    logger.info(`Cache TTL: ${cache.options.stdTTL} seconds`);
    console.log(`\n🚀 Server running at http://localhost:${PORT}`);
    console.log(`📊 Access the app at http://localhost:${PORT}`);
    console.log(`📖 API docs at http://localhost:${PORT}/api/docs`);
    console.log(`❤️  Health check at http://localhost:${PORT}/health\n`);
});

module.exports = app;
