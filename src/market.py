import numpy as np
import pandas as pd

class Market:
    def __init__(
        self,
        base_spread_bps: float,
        vol_spread_multiplier: float,
        liquidity_base: float,
        liquidity_sensitivity: float,
        vol_window: int,
        seed: int = 42,
    ):
        self.base_spread_bps = base_spread_bps
        self.vol_spread_multiplier = vol_spread_multiplier
        self.liquidity_base = liquidity_base
        self.liquidity_sensitivity = liquidity_sensitivity
        self.vol_window = vol_window
        self.rng = np.random.default_rng(seed)

    def compute_volatility(self, mid: pd.Series) -> pd.Series:
        rets = mid.pct_change()
        vol = rets.rolling(self.vol_window).std()
        # Smooth volatility to remove straight-line artifacts
        vol = vol.rolling(10, min_periods=1).mean()
        return vol.bfill().fillna(0.0)

    def make_quotes(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        vol = self.compute_volatility(df["mid"])
        df["vol"] = vol

        vol_z = (vol - vol.mean()) / (vol.std() + 1e-12)

        # Spread widens in high-vol regimes
        spread_bps = np.maximum(
            self.base_spread_bps,
            self.base_spread_bps * (1.0 + self.vol_spread_multiplier * np.maximum(0.0, vol_z)),
        )
        df["spread_bps"] = spread_bps

        df["spread"] = df["mid"] * (df["spread_bps"] / 10_000.0)
        df["bid"] = df["mid"] - df["spread"] / 2.0
        df["ask"] = df["mid"] + df["spread"] / 2.0

        # Liquidity drops when vol increases (simple proxy)
        liq = self.liquidity_base / (1.0 + self.liquidity_sensitivity * np.maximum(0.0, vol_z))
        df["liquidity"] = np.maximum(50_000.0, liq)

        return df
