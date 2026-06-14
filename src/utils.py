import pandas as pd
import numpy as np

def calculate_ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()

def calculate_macd(
    price_series: pd.Series, 
    fast_period: int = 12, 
    slow_period: int = 26, 
    signal_period: int = 9
) -> pd.DataFrame:
    df = pd.DataFrame(index=price_series.index)
    df['price'] = price_series
    df['fast_ema'] = calculate_ema(price_series, fast_period)
    df['slow_ema'] = calculate_ema(price_series, slow_period)
    df['macd_line'] = df['fast_ema'] - df['slow_ema']
    df['signal_line'] = calculate_ema(df['macd_line'], signal_period)
    
    df['prev_macd'] = df['macd_line'].shift(1)
    df['prev_signal'] = df['signal_line'].shift(1)
    
    df['long_entry'] = (df['macd_line'] > df['signal_line']) & (df['prev_macd'] <= df['prev_signal'])
    df['long_exit'] = (df['macd_line'] < df['signal_line']) & (df['prev_macd'] >= df['prev_signal'])
    
    df['signal'] = 0
    df.loc[df['long_entry'], 'signal'] = 1
    df.loc[df['long_exit'], 'signal'] = 0
    
    df.drop(columns=['prev_macd', 'prev_signal'], inplace=True)
    return df
