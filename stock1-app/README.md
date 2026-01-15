# Stock Price Retriever

A simple Python application that retrieves daily stock prices from Yahoo Finance.

## Features

- Interactive command-line interface
- Real-time stock price retrieval from Yahoo Finance
- Displays key metrics: Open, High, Low, Close, Volume
- Shows company name and date of the data
- User-friendly formatted output

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python app.py
```

Enter a stock symbol when prompted (e.g., `AAPL`, `MSFT`, `GOOGL`, `TSLA`).

The app will display:
- Company name
- Date of the most recent trading day
- Opening price
- Daily high
- Daily low
- Closing price
- Trading volume

Type `quit` or `exit` to close the application.

## Example

```
Welcome to Stock Price Retriever!
============================================================

Enter a stock symbol (or 'quit' to exit): aapl

Fetching data for AAPL...

============================================================
Stock Information for Apple Inc. (AAPL)
============================================================
Date:          2026-01-14
Open:          $235.50
High:          $238.75
Low:           $234.20
Close:         $237.45
Volume:        52,345,678
============================================================
```

## Requirements

- Python 3.7+
- yfinance
- pandas
- requests
