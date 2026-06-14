import yfinance as yf
import pandas as pd
import os

class DataSource:
    """
    A class to pull historical data for backtesting across multiple frameworks.
    """
    def __init__(self, symbol="AAPL", start_date="2025-01-01", end_date="2025-12-01", interval="1h"):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.interval = interval
        self.data_dir = os.path.dirname(os.path.abspath(__file__))
        
    def fetch_data(self) -> pd.DataFrame:
        """
        Fetches the historical data from Yahoo Finance.
        Returns a pandas DataFrame.
        """
        print(f"Fetching {self.symbol} data from {self.start_date} to {self.end_date} at {self.interval} interval...")
        df = yf.download(
            tickers=self.symbol,
            start=self.start_date,
            end=self.end_date,
            interval=self.interval,
            progress=False
        )
        
        # yfinance sometimes returns MultiIndex columns. Clean them up if so.
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)
            
        df.dropna(inplace=True)
        return df

    def save_to_csv(self, filename: str = None) -> str:
        """
        Fetches the data and saves it to a CSV file.
        Useful for frameworks like Nautilus Trader or MetaTrader 5 that might read from flat files.
        """
        if filename is None:
            safe_symbol = self.symbol.replace("=", "").replace("-", "")
            filename = f"{safe_symbol}_{self.interval}.csv"
            
        file_path = os.path.join(self.data_dir, filename)
        df = self.fetch_data()
        df.to_csv(file_path)
        print(f"Data successfully saved to {file_path}")
        return file_path

if __name__ == "__main__":
    # Example usage
    ds = DataSource()
    ds.save_to_csv()
