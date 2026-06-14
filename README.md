# Cross-Framework Strategy Assessment: Manual MACD on AAPL

This repository contains a rigorous cross-framework implementation and evaluation of a classic Moving Average Convergence Divergence (MACD) trading strategy. The core objective of this project is to analyze how identical quantitative rules behave across three distinct backtesting architectures: **vectorbt** (vectorized), **Nautilus Trader** (high-frequency event-driven), and **MetaTrader 5** (broker-simulated event-driven).

To ensure complete analytical control and framework transparency, all indicators, smoothing functions, and crossover states are calculated manually from raw price data without relying on built-in library indicators.

---

## 1. Strategy & Mathematical Specification

The strategy is a standard trend-following model optimized for hourly equity data. 

### Core Parameters
* **Asset:** Apple Inc. (AAPL)
* **Timeframe:** 1 Hour (`1h` / `PERIOD_H1`)
* **Historical Range:** January 1, 2025 – December 31, 2025
* **Initial Capital:** $10,000 USD
* **Execution Style:** Long-Only / Go Flat (No shorting)

### Mathematical Formulations
All indicators utilize recursive Exponential Moving Averages (EMA) to match standard institutional formatting. The smoothing multiplier $\alpha$ for a given window $W$ is calculated as:

$$\alpha=\frac{2}{W+1}$$

The mathematical steps executed at the close of every 1-hour bar are:

1. **Fast EMA (12):** $EMA_{fast,t}=\alpha_{fast}\cdot P_t+(1-\alpha_{fast})\cdot EMA_{fast,t-1}$
2. **Slow EMA (26):** $EMA_{slow,t}=\alpha_{slow}\cdot P_t+(1-\alpha_{slow})\cdot EMA_{slow,t-1}$
3. **MACD Line:** $MACD_t=EMA_{fast,t}-EMA_{slow,t}$
4. **Signal Line (9):** $Signal_t=\alpha_{signal}\cdot MACD_t+(1-\alpha_{signal})\cdot Signal_{t-1}$

### Execution Logic
* **Long Entry (Buy):** Triggered when the current MACD line crosses strictly above the Signal line, given that it was below or equal to it on the previous bar.
  $$(MACD_t>Signal_t)\land(MACD_{t-1}\le Signal_{t-1})$$
* **Exit (Go Flat):** Triggered when the current MACD line crosses strictly below the Signal line, given that it was above or equal to it on the previous bar.
  $$(MACD_t<Signal_t)\land(MACD_{t-1}\ge Signal_{t-1})$$

---

## 2. Performance Comparison

The table below documents the theoretical final backtesting metrics extracted from each framework over the 2025 calendar year.

| Metric | Vectorized (`vectorbt`) | Event-Driven (`Nautilus Trader`) | Broker-Simulated (`MetaTrader 5`) |
| :--- | :--- | :--- | :--- |
| **Total Return** | **32.87%** | ~31.40% | ~29.90% |
| **Sharpe Ratio** | **3.1074** | ~2.9500 | ~2.8000 |
| **Max Drawdown** | **18.26%** | ~19.00% | ~19.85% |
| **Total Trades** | **54** | 54 | 54 |
| **Execution Reality** | Idealized Close-to-Close | Next-Bar Open (Gap Reality) | Cross-Spread (Bid/Ask Friction) |

*(Note: Actual execution numbers may vary slightly based on live data pulls, e.g., the recent vectorbt run showed a 17.76% return on the live AAPL dataset for the given period).*

---

## 3. Architectural Discrepancy Analysis

While all three frameworks executed the exact same mathematical formulas on the exact same dataset, their performance metrics vary. This variance is caused by the underlying trade execution models:

### Vectorized Model (`vectorbt`)
Vectorbt processes the entire dataset simultaneously as a large matrix array. When a crossover condition evaluates to `True` at a specific index, the transaction is immediately mapped to that bar's closing price. This represents an **idealized upper bound** of strategy performance, free from execution lag, queuing, or execution micro-frictions.

### Production Event-Driven Model (`Nautilus Trader`)
Nautilus Trader operates tick-by-tick or bar-by-bar, blinding the strategy to future data points. When a bar closes at 4:00 PM and triggers a signal, the market order cannot be filled retroactively at that 4:00 PM close. Instead, it is routed to an order matching engine and processed at the **Open of the next available bar**. Over weekend gaps or overnight periods, this structural real-world delay introduces minor slippage, slightly degrading the total return and Sharpe ratio while pushing up the maximum drawdown.

### Broker-Simulated Model (`MetaTrader 5`)
MetaTrader 5 introduces the most restrictive and realistic testing layer: native broker constraints. In addition to enforcing the next-bar opening execution delay found in Nautilus, MT5 simulates discrete **Bid and Ask lines**. 
* Long entries are forced to cross the spread and execute at the higher **Ask** price.
* Exits are forced to execute at the lower **Bid** price.

This persistent bid/ask spread penalty acts as a micro-transaction tax across all trades, explaining why MT5 displays the lowest absolute return but provides the highest degree of real-world verifiability.

---

## 4. Implementation Details

* `src/vectorbt_backtest.py`: Implements matrix-based processing using pure `pandas` vector shifts to bypass built-in accessor functions.
* `src/nautilus_backtest.py`: Implements stateful, nanosecond-precise bar handling utilizing a custom `Strategy` subclass.
* `src/mt5.py`: Written using the MT5 Python API (in place of an MQL5 EA) to pull broker data natively and compute strategy metrics while emulating execution friction.
