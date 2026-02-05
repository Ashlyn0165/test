# 📈 Stock2-App - Advanced Stock Analysis Application

A professional Node.js stock analysis application with technical indicators (SMA20, SMA50, RSI) using Alpha Vantage API.

## ✨ Features

- **Real-time Stock Data**: Fetch daily stock prices from Alpha Vantage API
- **Technical Indicators**:
  - SMA 20 (20-day Simple Moving Average)
  - SMA 50 (50-day Simple Moving Average)
  - RSI (14-day Relative Strength Index)
- **Smart Caching**: 1-hour cache to minimize API calls
- **Rate Limiting**: Built-in 13-second delay for free tier (5 requests/minute)
- **Interactive Charts**: Beautiful Chart.js visualizations
- **S&P 500 Stocks**: Pre-configured with popular stocks
- **Comprehensive Logging**: Winston logger for debugging
- **Error Handling**: Clear error messages for all scenarios

## 🚀 Quick Start

### Prerequisites

- Node.js (v14 or higher)
- Alpha Vantage API Key ([Get free key](https://www.alphavantage.co/support/#api-key))

### Installation

1. **Clone or download the project**
   ```bash
   cd d:/Project/stock2-app
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   
   Create a `.env` file in the root directory:
   ```env
   ALPHA_VANTAGE_API_KEY=your_actual_api_key_here
   PORT=3006
   NODE_ENV=development
   CACHE_TTL=3600
   REQUEST_DELAY=13
   ```

4. **Start the server**
   ```bash
   npm start
   ```
   
   Or for development with auto-reload:
   ```bash
   npm run dev
   ```

5. **Open in browser**
   ```
   http://localhost:3006
   ```

## 📖 API Documentation

### Endpoints

#### `GET /health`
Health check endpoint
- **Response**: Server status, uptime, cache statistics

#### `GET /api/stock/:symbol`
Get stock data with technical indicators
- **Parameters**: 
  - `symbol` (path): Stock symbol (e.g., AAPL, MSFT)
- **Response**: Stock data with SMA20, SMA50, and RSI
- **Cache**: Results cached for 1 hour
- **Rate Limit**: 13-second delay between requests

#### `GET /api/cache/stats`
Get cache statistics
- **Response**: Cached symbols and cache stats

#### `DELETE /api/cache/:symbol`
Clear cache for specific symbol
- **Parameters**: 
  - `symbol` (path): Stock symbol to clear

#### `DELETE /api/cache`
Clear all cache

#### `GET /api/docs`
API documentation

### Example Response

```json
{
  "symbol": "AAPL",
  "companyName": "AAPL",
  "lastRefreshed": "2024-01-15",
  "timestamp": 1705334400000,
  "data": {
    "dates": ["2023-01-01", "2023-01-02", ...],
    "prices": [150.25, 152.30, ...],
    "sma20": {
      "values": [148.50, 149.20, ...],
      "startIndex": 19
    },
    "sma50": {
      "values": [145.80, 146.10, ...],
      "startIndex": 49
    },
    "rsi": {
      "values": [65.5, 68.2, ...],
      "startIndex": 14
    },
    "summary": {
      "currentPrice": 185.50,
      "currentSMA20": 183.20,
      "currentSMA50": 178.90,
      "currentRSI": 62.5,
      "dataPoints": 365
    }
  },
  "cached": false
}
```

## 🎯 Technical Indicators Explained

### SMA (Simple Moving Average)
- **SMA 20**: Average of last 20 days closing prices
- **SMA 50**: Average of last 50 days closing prices
- **Usage**: 
  - Price > SMA: Bullish trend
  - Price < SMA: Bearish trend
  - SMA 20 crosses above SMA 50: Golden Cross (buy signal)
  - SMA 20 crosses below SMA 50: Death Cross (sell signal)

### RSI (Relative Strength Index)
- **Range**: 0-100
- **Overbought**: RSI > 70 (potential sell signal)
- **Oversold**: RSI < 30 (potential buy signal)
- **Neutral**: 30 < RSI < 70

## 🛠️ Tech Stack

### Backend
- **Node.js**: Runtime environment
- **Express**: Web framework
- **Axios**: HTTP client for API calls
- **Winston**: Logging
- **Node-Cache**: In-memory caching
- **CORS**: Cross-origin support

### Frontend
- **Vanilla JavaScript**: No framework dependencies
- **Chart.js**: Interactive charts
- **Responsive CSS**: Mobile-friendly design

## 📁 Project Structure

```
stock2-app/
├── config/
│   └── logger.js              # Winston logger configuration
├── utils/
│   └── technicalIndicators.js # SMA and RSI calculations
├── public/
│   ├── index.html             # Frontend UI
│   └── app.js                 # Frontend JavaScript
├── logs/                      # Log files (auto-generated)
├── server.js                  # Main server file
├── package.json               # Dependencies
├── .env.example               # Environment template
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ALPHA_VANTAGE_API_KEY` | demo | Your Alpha Vantage API key |
| `PORT` | 3006 | Server port |
| `NODE_ENV` | development | Environment mode |
| `CACHE_TTL` | 3600 | Cache TTL in seconds (1 hour) |
| `REQUEST_DELAY` | 13 | Delay between API requests (seconds) |

### Alpha Vantage API Limits

- **Free Tier**: 5 requests per minute, 500 requests per day
- **Solution**: 13-second delay + 1-hour caching

## 🔍 Usage Examples

### 1. Basic Stock Analysis
```javascript
// Select AAPL from dropdown or enter custom symbol
// Click "Analyze" button
// View price chart, moving averages, and RSI
```

### 2. Quick Analysis
```javascript
// Click any quick button (AAPL, MSFT, GOOGL, etc.)
// Data loads automatically
```

### 3. API Usage
```bash
# Get stock data
curl http://localhost:3006/api/stock/AAPL

# Check server health
curl http://localhost:3006/health

# View API docs
curl http://localhost:3006/api/docs
```

## 🐛 Error Handling

| Error | Status | Description |
|-------|--------|-------------|
| Invalid Symbol | 400 | Stock symbol format invalid |
| Rate Limit | 429 | Too many requests, retry after delay |
| Server Error | 500 | Internal server error |
| No Data | 404 | No data available for symbol |

## 📊 Supported Stocks

Pre-configured with popular S&P 500 stocks:

- **Technology**: AAPL, MSFT, GOOGL, META, NVDA, TSLA, AMZN
- **Finance**: JPM, BAC, WFC, GS
- **Healthcare**: JNJ, UNH, PFE
- **Consumer**: KO, PEP, WMT, NKE

Can analyze any valid stock symbol!

## 🔒 Security Notes

- Never commit `.env` file with real API keys
- Use `.env.example` as template
- Keep logs directory in `.gitignore`
- API key exposed in demo mode only

## 📝 Development

### Run in Development Mode
```bash
npm run dev  # Auto-reload with nodemon
```

### Check Logs
```bash
# Error logs
cat logs/error.log

# All logs
cat logs/combined.log
```

### Clear Cache
```bash
# Via API
curl -X DELETE http://localhost:3006/api/cache
```

## 🤝 Contributing

Feel free to fork, modify, and improve!

## 📄 License

MIT License

## 🙏 Credits

- Data: [Alpha Vantage API](https://www.alphavantage.co/)
- Charts: [Chart.js](https://www.chartjs.org/)
- Icons: Emoji

## 📞 Support

For issues or questions:
1. Check logs in `logs/` directory
2. Verify API key in `.env`
3. Ensure Node.js version >= 14
4. Check Alpha Vantage API status

---

**Built with ❤️ using Node.js and Chart.js**
