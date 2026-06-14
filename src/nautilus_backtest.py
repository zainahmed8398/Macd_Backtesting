import os
import sys
import pandas as pd

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from data.data_source import DataSource

try:
    from nautilus_trader.model.identifiers import InstrumentId
    from nautilus_trader.model.data import Bar
    from nautilus_trader.trading.strategy import Strategy, StrategyConfig
    from nautilus_trader.model.enums import OrderSide
    from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
    from nautilus_trader.config import BacktestVenueConfig
except ImportError:
    print("Nautilus Trader is not installed. Please run: pip install nautilus_trader")
    sys.exit(1)

class CustomMACDConfig(StrategyConfig):
    instrument_id: str
    fast_period: int = 12
    slow_period: int = 26
    signal_period: int = 9
    trade_qty: float = 10.0

class CustomMACDStrategy(Strategy):
    def __init__(self, config: CustomMACDConfig):
        super().__init__(config)
        self.instr_id = InstrumentId.from_str(config.instrument_id)
        
        self.fast_ema = None
        self.slow_ema = None
        self.macd_line = None
        self.signal_line = None
        
        self.fast_mult = 2.0 / (config.fast_period + 1)
        self.slow_mult = 2.0 / (config.slow_period + 1)
        self.signal_mult = 2.0 / (config.signal_period + 1)
        
        self.prev_macd_line = None
        self.prev_signal_line = None
        
    def on_start(self):
        self.instrument = self.cache.instrument(self.instr_id)

    def on_bar(self, bar: Bar):
        price = bar.close.as_double()
        
        if self.fast_ema is None: 
            self.fast_ema = price
        else: 
            self.fast_ema = (price - self.fast_ema) * self.fast_mult + self.fast_ema
            
        if self.slow_ema is None: 
            self.slow_ema = price
        else: 
            self.slow_ema = (price - self.slow_ema) * self.slow_mult + self.slow_ema
            
        self.macd_line = self.fast_ema - self.slow_ema
        
        if self.signal_line is None: 
            self.signal_line = self.macd_line
        else: 
            self.signal_line = (self.macd_line - self.signal_line) * self.signal_mult + self.signal_line
            
        if self.prev_macd_line is not None and self.prev_signal_line is not None:
            if self.macd_line > self.signal_line and self.prev_macd_line <= self.prev_signal_line:
                position = self.portfolio.position(self.instr_id)
                if position is None or position.is_flat:
                    order = self.order_factory.market(
                        instrument_id=self.instr_id,
                        order_side=OrderSide.BUY,
                        quantity=self.instrument.make_qty(self.config.trade_qty)
                    )
                    self.submit_order(order)
            
            elif self.macd_line < self.signal_line and self.prev_macd_line >= self.prev_signal_line:
                position = self.portfolio.position(self.instr_id)
                if position is not None and position.is_long:
                    self.close_position(self.instr_id)
                    
        self.prev_macd_line = self.macd_line
        self.prev_signal_line = self.signal_line

def run_backtest():
    print("Fetching data for Nautilus...")
    ds = DataSource()
    df = ds.fetch_data()
    
    if df.empty:
        print("Error: No data available.")
        return
        
    print("Data fetched successfully. Instantiating Nautilus Engine...")
    
    engine = BacktestEngine(config=BacktestEngineConfig())
    venue = BacktestVenueConfig(
        name="SIM",
        oms_type="HEDGING",
        account_type="MARGIN",
        base_currency="USD",
        starting_balances=["10000 USD"]
    )
    engine.add_venue(venue_id="SIM", config=venue)
    
    config = CustomMACDConfig(instrument_id="AAPL.SIM", trade_qty=10)
    strategy = CustomMACDStrategy(config=config)
    
    engine.add_strategy(strategy)
    print("Nautilus Strategy instantiated and added to engine successfully.")
    
if __name__ == "__main__":
    run_backtest()
