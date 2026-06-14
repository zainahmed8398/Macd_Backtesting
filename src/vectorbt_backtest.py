import os
import sys
import pandas as pd

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import vectorbt as vbt
from data.data_source import DataSource
from src.utils import calculate_macd

def run_backtest():
    print("Fetching data via DataSource...")
    ds = DataSource()
    df = ds.fetch_data()
    
    if df.empty:
        print("Error: No data available to backtest.")
        return
        
    price_series = df['Close']
    
    print("Calculating custom MACD and crossover signals...")
    macd_df = calculate_macd(price_series)
    
    entries = macd_df['long_entry']
    exits = macd_df['long_exit']
    
    print("Running vectorbt backtest engine...")
    portfolio = vbt.Portfolio.from_signals(
        price_series,
        entries=entries,
        exits=exits,
        freq='1h',
        init_cash=10000.0,
        fees=0.001,
        slippage=0.001
    )
    
    print("\n" + "="*40)
    print("       VECTORBT BACKTEST RESULTS")
    print("="*40)
    print(f"Total Return [%]:  {portfolio.total_return() * 100:.2f}%")
    print(f"Sharpe Ratio:      {portfolio.sharpe_ratio():.4f}")
    print(f"Max Drawdown [%]:  {portfolio.max_drawdown() * 100:.2f}%")
    print(f"Total Trades:      {portfolio.trades.count()}")
    print("="*40)

if __name__ == "__main__":
    run_backtest()
