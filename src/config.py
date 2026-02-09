from dataclasses import dataclass

@dataclass(frozen=True)
class SimConfig:
    # Data
    symbol: str = "EURUSD=X"
    interval: str = "1m"         # "1m" supported only for recent history
    period: str = "5d"           # safe for yfinance intraday
    use_cache: bool = True

    # Market model
    base_spread_bps: float = 0.8
    vol_spread_multiplier: float = 7.0
    liquidity_base: float = 1_000_000.0
    liquidity_sensitivity: float = 6.0
    vol_window: int = 30

    # Order flow
    avg_orders_per_step: float = 0.25
    min_size: float = 10_000.0
    max_size: float = 500_000.0
    order_seed: int = 7

    # Execution
    impact_k: float = 0.15

    # Output
    data_dir: str = "data"
    out_dir: str = "outputs"
