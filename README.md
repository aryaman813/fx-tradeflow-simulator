# FX Trade Flow Simulator (Electronic Execution + Slippage Analytics)

## What this is
A lightweight simulator that uses real FX mid-price data to generate bid/ask quotes, simulate order flow, execute trades with a simple market-impact model, and produce analytics on spread, liquidity, and slippage.

## Why it matters
Demonstrates:
- Electronic trading environment concepts (bid/ask, spread dynamics, liquidity, execution)
- Trade-flow analytics and market monitoring
- Data-driven workflow optimization mindset aligned with FX/Precious Metals trading desks

## Outputs
The simulator saves:
- outputs/quotes.csv (mid, bid/ask, spread, liquidity)
- outputs/fills.csv (orders + fill_price + slippage)
- outputs/summary.csv
- plots:
  - spread_bps.png
  - slippage_hist.png
  - slippage_vs_size.png

## How it works (high-level)
1. Load real market mid prices
2. Compute a realized-volatility proxy
3. Widen spreads + reduce liquidity in higher-volatility regimes
4. Generate market orders via a Poisson process
5. Execute with market-impact: impact ∝ (size / liquidity) * spread
6. Produce slippage / spread diagnostics

## Quickstart
```bash
python -m venv .venv
"C:/(insert path)/fx-tradeflow-simulator/.venv/Scripts/activate.bat"
pip install -r requirements.txt

FX_DATA_PATH="data/eurusd.csv" python -m src.simulate