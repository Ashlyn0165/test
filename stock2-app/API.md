# 📖 Stock2-App API Documentation

Complete API reference for the Stock Analysis Application.

## Base URL

```
http://localhost:3006
```

---

## Endpoints

### 1. Health Check

**GET** `/health`

Check server health and status.

#### Response

```json
{
  "status": "OK",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "uptime": 3600.5,
  "cache": {
    "keys": 5,
    "stats": {
      "hits": 10,
      "misses": 5,
      "keys": 5,
      "ksize": 5,
      "vsize": 50000
    }
  }
}
```

---

### 2. Get Stock Data with Technical Indicators

**GET** `/api/stock/:symbol`

Fetch stock data and calculate technical indicators (SMA20, SMA50, RSI).

#### Parameters

| Parameter | Type | Location | Required | Description |
|-----------|------|----------|----------|-------------|
| symbol | string | path | Yes | Stock ticker symbol (e.g., AAPL, MSFT) |

#### Example Request

```bash
curl http://localhost:3006/api/stock/AAPL
```

#### Success Response (200 OK)

```json
{
  "symbol": "AAPL",
  "companyName": "AAPL",
  "lastRefreshed": "2024-01-15",
  "timestamp": 1705334400000,
  "data": {
    "dates": [
      "2023-01-01",
      "2023-01-02",
      "..."
    ],
    "prices": [150.25, 152.30, 153.10],
    "sma20": {
      "values": [148.50, 149.20, 150.00],
      "startIndex": 19
    },
    "sma50": {
      "values": [145.80, 146.10, 146.50],
      "startIndex": 49
    },
    "rsi": {
      "values": [65.5, 68.2, 70.1],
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

#### Error Responses

**400 Bad Request** - Invalid stock symbol
```json
{
  "error": "Invalid stock symbol",
  "message": "Stock symbol must be 1-5 uppercase letters (e.g., AAPL, MSFT)"
}
```

**429 Too Many Requests** - Rate limit exceeded
```json
{
  "error": "Rate Limit Exceeded",
  "message": "API rate limit exceeded. Please try again later.",
  "retryAfter": 13
}
```

**500 Internal Server Error** - Server error
```json
{
  "error": "Server Error",
  "message": "Failed to fetch stock data"
}
```

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| symbol | string | Stock ticker symbol |
| companyName | string | Company name from Alpha Vantage |
| lastRefreshed | string | Date of last data update |
| timestamp | number | Unix timestamp when data was fetched |
| data.dates | array | Array of dates (YYYY-MM-DD) |
| data.prices | array | Array of closing prices |
| data.sma20 | object | 20-day Simple Moving Average data |
| data.sma50 | object | 50-day Simple Moving Average data |
| data.rsi | object | Relative Strength Index data |
| data.summary | object | Summary statistics |
| cached | boolean | Whether data was returned from cache |

#### Notes

- **First Request**: Takes 13+ seconds due to rate limiting
- **Cached Requests**: Instant response if data is in cache (1-hour TTL)
- **Data Points**: Returns full historical data (100+ days minimum)

---

### 3. Get Cache Statistics

**GET** `/api/cache/stats`

Get information about cached data.

#### Response

```json
{
  "cachedSymbols": ["AAPL", "MSFT", "GOOGL"],
  "stats": {
    "hits": 15,
    "misses": 8,
    "keys": 3,
    "ksize": 3,
    "vsize": 150000
  }
}
```

---

### 4. Clear Specific Symbol Cache

**DELETE** `/api/cache/:symbol`

Clear cache for a specific stock symbol.

#### Parameters

| Parameter | Type | Location | Required | Description |
|-----------|------|----------|----------|-------------|
| symbol | string | path | Yes | Stock ticker symbol |

#### Example Request

```bash
curl -X DELETE http://localhost:3006/api/cache/AAPL
```

#### Success Response (200 OK)

```json
{
  "message": "Cache cleared for AAPL"
}
```

#### Error Response (404 Not Found)

```json
{
  "message": "No cache found for AAPL"
}
```

---

### 5. Clear All Cache

**DELETE** `/api/cache`

Clear all cached data.

#### Example Request

```bash
curl -X DELETE http://localhost:3006/api/cache
```

#### Response (200 OK)

```json
{
  "message": "All cache cleared"
}
```

---

### 6. API Documentation

**GET** `/api/docs`

Get API documentation in JSON format.

#### Response

```json
{
  "version": "1.0.0",
  "endpoints": [
    {
      "method": "GET",
      "path": "/health",
      "description": "健康检查接口",
      "response": "Server health status"
    }
  ],
  "technicalIndicators": {
    "SMA20": "20日简单移动平均线",
    "SMA50": "50日简单移动平均线",
    "RSI": "相对强弱指标 (14日周期)"
  },
  "rateLimit": {
    "requestDelay": "13 seconds",
    "reason": "Alpha Vantage free tier: 5 requests/minute"
  }
}
```

---

## Technical Indicators

### SMA (Simple Moving Average)

**Formula**: Sum of closing prices over N days / N

**SMA20**: 20-day moving average
- Tracks short-term price trend
- More responsive to recent price changes

**SMA50**: 50-day moving average
- Tracks medium-term price trend
- Smoother, less sensitive to daily fluctuations

**Trading Signals**:
- Price > SMA: Bullish (uptrend)
- Price < SMA: Bearish (downtrend)
- SMA20 crosses above SMA50: Golden Cross (strong buy signal)
- SMA20 crosses below SMA50: Death Cross (strong sell signal)

### RSI (Relative Strength Index)

**Formula**: RSI = 100 - (100 / (1 + RS))  
where RS = Average Gain / Average Loss over 14 days

**Interpretation**:
- **0-30**: Oversold (potential buy signal)
- **30-70**: Neutral zone
- **70-100**: Overbought (potential sell signal)

**Usage**:
- RSI > 70: Consider taking profits
- RSI < 30: Consider buying opportunity
- RSI divergence: Price makes new high but RSI doesn't (bearish divergence)

---

## Rate Limiting

### Alpha Vantage Free Tier

- **5 requests per minute**
- **500 requests per day**

### Implementation

1. **Request Delay**: 13-second minimum between API calls
2. **Caching**: 1-hour TTL to reduce API usage
3. **Queue System**: Requests are queued and processed sequentially

### Best Practices

- Use cached data when available
- Batch analysis for multiple stocks
- Implement retry logic with exponential backoff
- Monitor rate limit headers

---

## Error Handling

### Error Codes

| Code | Description | Action |
|------|-------------|--------|
| 400 | Bad Request | Check symbol format |
| 429 | Rate Limit | Wait 13 seconds and retry |
| 500 | Server Error | Check logs, retry later |
| 503 | Service Unavailable | Alpha Vantage down |

### Error Response Format

```json
{
  "error": "Error Type",
  "message": "Detailed error message",
  "retryAfter": 13
}
```

---

## Data Format

### Date Format

All dates in **ISO 8601** format: `YYYY-MM-DD`

Example: `2024-01-15`

### Price Format

All prices as **float** with 2 decimal places.

Example: `185.50`

### Arrays

- **Chronological Order**: Oldest to newest
- **Aligned Data**: prices[i] corresponds to dates[i]
- **Indicators**: May start at different indices (startIndex field)

---

## Examples

### JavaScript (Frontend)

```javascript
// Fetch stock data
fetch('http://localhost:3006/api/stock/AAPL')
  .then(response => response.json())
  .then(data => {
    console.log('Current Price:', data.data.summary.currentPrice);
    console.log('RSI:', data.data.summary.currentRSI);
  })
  .catch(error => console.error('Error:', error));
```

### cURL

```bash
# Get stock data
curl http://localhost:3006/api/stock/AAPL

# With headers
curl -H "Content-Type: application/json" \
     http://localhost:3006/api/stock/MSFT

# Clear cache
curl -X DELETE http://localhost:3006/api/cache/AAPL
```

### Python

```python
import requests

# Fetch stock data
response = requests.get('http://localhost:3006/api/stock/AAPL')
data = response.json()

print(f"Current Price: ${data['data']['summary']['currentPrice']}")
print(f"RSI: {data['data']['summary']['currentRSI']}")
```

---

## Webhooks & Integrations

Currently not supported. Future versions may include:
- Webhook notifications for price alerts
- Integration with trading platforms
- Real-time WebSocket updates

---

## Versioning

Current Version: **1.0.0**

API versioning will be implemented in future releases.

---

## Support

For issues:
1. Check server logs: `logs/error.log`
2. Verify API key configuration
3. Test with `/health` endpoint
4. Check Alpha Vantage service status

---

**Last Updated**: 2024-01-15
