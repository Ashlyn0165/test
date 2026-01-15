import yfinance as yf
from datetime import datetime
import sys

def get_stock_price(symbol):
    """
    Retrieve daily stock price information for a given symbol.
    
    Args:
        symbol (str): Stock ticker symbol (e.g., 'AAPL', 'MSFT')
    
    Returns:
        dict: Dictionary containing stock price information or None if failed
    """
    try:
        # Validate input
        if not symbol or not isinstance(symbol, str):
            print("错误：股票代码无效")
            return None
        
        symbol = symbol.upper().strip()
        
        # Create a Ticker object
        stock = yf.Ticker(symbol)
        
        # Get historical data for the last 5 days
        hist = stock.history(period="5d")
        
        # Check if data is available
        if hist.empty:
            print(f"错误：未找到股票代码 '{symbol}' 的数据，请检查代码是否正确")
            return None
        
        # Get the most recent day's data
        latest_data = hist.iloc[-1]
        latest_date = hist.index[-1]
        
        # Safely get additional stock info
        try:
            info = stock.info
            company_name = info.get('longName', info.get('shortName', symbol))
        except Exception:
            # If info retrieval fails, just use the symbol
            company_name = symbol
        
        # Validate and extract data with error handling
        try:
            stock_info = {
                'symbol': symbol,
                'company': company_name,
                'date': latest_date.strftime('%Y-%m-%d'),
                'open': round(float(latest_data['Open']), 2) if 'Open' in latest_data else 0.0,
                'high': round(float(latest_data['High']), 2) if 'High' in latest_data else 0.0,
                'low': round(float(latest_data['Low']), 2) if 'Low' in latest_data else 0.0,
                'close': round(float(latest_data['Close']), 2) if 'Close' in latest_data else 0.0,
                'volume': int(latest_data['Volume']) if 'Volume' in latest_data else 0
            }
            return stock_info
        except (KeyError, ValueError, TypeError) as e:
            print(f"错误：数据解析失败 - {e}")
            return None
    
    except ConnectionError:
        print("错误：网络连接失败，请检查您的网络连接")
        return None
    except Exception as e:
        print(f"错误：获取股票数据时发生异常 - {type(e).__name__}: {str(e)}")
        return None

def display_stock_info(stock_data):
    """Display stock information in a formatted way."""
    if not stock_data:
        print("无法获取股票数据，请检查股票代码后重试\n")
        return
    
    try:
        print("\n" + "="*60)
        print(f"股票信息：{stock_data['company']} ({stock_data['symbol']})")
        print("="*60)
        print(f"日期:          {stock_data['date']}")
        print(f"开盘价:        ${stock_data['open']:,.2f}")
        print(f"最高价:        ${stock_data['high']:,.2f}")
        print(f"最低价:        ${stock_data['low']:,.2f}")
        print(f"收盘价:        ${stock_data['close']:,.2f}")
        print(f"成交量:        {stock_data['volume']:,}")
        
        # Calculate daily change
        if stock_data['open'] > 0:
            change = stock_data['close'] - stock_data['open']
            change_percent = (change / stock_data['open']) * 100
            change_str = f"+${change:.2f} (+{change_percent:.2f}%)" if change >= 0 else f"-${abs(change):.2f} ({change_percent:.2f}%)"
            print(f"涨跌幅:        {change_str}")
        
        print("="*60 + "\n")
    except (KeyError, TypeError, ValueError) as e:
        print(f"显示数据时出错: {e}\n")

def main():
    """Main application loop."""
    print("\n" + "="*60)
    print("欢迎使用股票价格查询系统！")
    print("="*60)
    print("提示：输入股票代码（如 AAPL, MSFT, GOOGL 等）")
    print("      输入 'quit' 或 'exit' 退出程序")
    print("="*60)
    
    while True:
        try:
            # Get stock symbol from user
            symbol = input("\n请输入股票代码: ").strip()
            
            # Check for exit commands
            if symbol.lower() in ['quit', 'exit', 'q', '退出']:
                print("\n感谢使用股票价格查询系统，再见！\n")
                break
            
            # Validate input
            if not symbol:
                print("提示：请输入有效的股票代码")
                continue
            
            # Check if input contains only valid characters
            if not symbol.replace('.', '').replace('-', '').isalnum():
                print("提示：股票代码格式不正确，请只使用字母、数字、点号和连字符")
                continue
            
            print(f"\n正在获取 {symbol.upper()} 的数据...")
            
            # Retrieve and display stock data
            stock_data = get_stock_price(symbol)
            display_stock_info(stock_data)
            
        except KeyboardInterrupt:
            print("\n\n检测到中断信号，正在退出...")
            print("感谢使用股票价格查询系统，再见！\n")
            sys.exit(0)
        except EOFError:
            print("\n\n输入结束，正在退出...")
            print("感谢使用股票价格查询系统，再见！\n")
            sys.exit(0)
        except Exception as e:
            print(f"\n发生未预期的错误: {type(e).__name__}: {str(e)}")
            print("请重试或输入 'quit' 退出\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n程序发生严重错误: {e}")
        sys.exit(1)
