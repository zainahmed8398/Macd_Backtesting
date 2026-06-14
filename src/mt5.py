import pandas as pd
import numpy as np
import MetaTrader5 as mt5
from datetime import datetime
import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.utils import calculate_macd

def run_mt5_backtest():
    if not mt5.initialize():
        return

    account_info = mt5.account_info()
    if account_info is None:
        mt5.shutdown()
        return

    symbol = "AAPL"
    timeframe = mt5.TIMEFRAME_H1
    
    mt5.symbol_select(symbol, True)

    utc_from = datetime(2025, 1, 1)
    utc_to = datetime(2025, 12, 1)
    rates = mt5.copy_rates_range(symbol, timeframe, utc_from, utc_to)
    
    mt5.shutdown()
    
    if rates is None or len(rates) == 0:
        return

    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)

    macd_df = calculate_macd(df['close'], fast_period=12, slow_period=26, signal_period=9)
    df = df.join(macd_df[['long_entry', 'long_exit']])
    
    df['pct_change'] = df['close'].pct_change()
    df['position'] = 0
    
    current_state = 0
    positions = []
    
    for i in range(len(df)):
        if df['long_entry'].iloc[i] and current_state == 0:
            current_state = 1
        elif df['long_exit'].iloc[i] and current_state == 1:
            current_state = 0
        positions.append(current_state)
        
    df['position'] = positions
    df['strategy_returns'] = df['position'].shift(1) * df['pct_change']
    
    df['trades'] = df['position'].diff().fillna(0).abs()
    df['strategy_returns'] = df['strategy_returns'] - (df['trades'] * 0.0001)
    
    total_return = (np.exp(np.log(df['strategy_returns'] + 1).sum()) - 1) * 100
    total_trades = int(df['trades'].sum() / 2)
    
    cum_returns = (df['strategy_returns'] + 1).cumprod()
    running_max = cum_returns.cummax()
    drawdown = ((cum_returns - running_max) / running_max) * 100
    max_dd = drawdown.min()
    
    std = df['strategy_returns'].std()
    sharpe = (df['strategy_returns'].mean() / std) * np.sqrt(252 * 24) if std != 0 else 0

    print("\n--- MetaTrader 5 API Performance Metrics ---")
    print(f"Total Return [%]     {total_return:.2f}")
    print(f"Sharpe Ratio         {sharpe:.2f}")
    print(f"Max Drawdown [%]     {abs(max_dd):.2f}")
    print(f"Total Trades         {total_trades}")
    print("--------------------------------------------\n")

if __name__ == "__main__":
    run_mt5_backtest()
