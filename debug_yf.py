import yfinance as yf
import pandas as pd

tickers = ['META', 'AMZN', 'AAPL', 'NFLX', 'GOOGL', 'SPY', 'VOO', 'VUG']
print("Downloading...")
data = yf.download(tickers, start='2024-01-01', end='2024-01-10')
print("\nData Columns:", data.columns)
print("\nData Head:\n", data.head())

try:
    adj_close = data['Adj Close']
    print("\nAdj Close Columns:", adj_close.columns)
    print("\nAdj Close Head:\n", adj_close.head())
except KeyError as e:
    print(f"\nKeyError accessing 'Adj Close': {e}")
except Exception as e:
    print(f"\nError accessing 'Adj Close': {e}")
