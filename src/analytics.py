import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def regime_flags(quotes: pd.DataFrame) -> pd.Series:
    # High vol = top 20%, Low vol = bottom 20%
    q80 = quotes["vol"].quantile(0.80)
    q20 = quotes["vol"].quantile(0.20)
    flags = pd.Series("MID", index=quotes.index)
    flags[quotes["vol"] >= q80] = "HIGH_VOL"
    flags[quotes["vol"] <= q20] = "LOW_VOL"
    return flags

def monitoring_alerts(quotes: pd.DataFrame, spread_bps_threshold: float = 5.0) -> pd.DataFrame:
    alerts = quotes.loc[quotes["spread_bps"] >= spread_bps_threshold, ["timestamp", "spread_bps", "vol"]].copy()
    alerts["alert"] = "SPREAD_WIDENING"
    return alerts

def summary_table(quotes: pd.DataFrame, fills: pd.DataFrame) -> pd.DataFrame:
    base = {
        "n_steps": int(len(quotes)),
        "avg_spread_bps": float(quotes["spread_bps"].mean()),
        "p95_spread_bps": float(quotes["spread_bps"].quantile(0.95)),
        "min_liquidity": float(quotes["liquidity"].min()),
    }

    if fills.empty:
        return pd.DataFrame([{**base, "n_orders": 0}])

    return pd.DataFrame([{
        **base,
        "n_orders": int(len(fills)),
        "avg_order_size": float(fills["size"].mean()),
        "avg_slippage_bps": float(fills["slippage_bps"].mean()),
        "p95_slippage_bps": float(fills["slippage_bps"].quantile(0.95)),
    }])

def regime_summary(quotes: pd.DataFrame, fills: pd.DataFrame) -> pd.DataFrame:
    q = quotes.copy()
    q["regime"] = regime_flags(q)

    out = []
    for r in ["LOW_VOL", "MID", "HIGH_VOL"]:
        q_r = q[q["regime"] == r]
        row = {
            "regime": r,
            "steps": int(len(q_r)),
            "avg_spread_bps": float(q_r["spread_bps"].mean()) if len(q_r) else np.nan,
            "avg_liquidity": float(q_r["liquidity"].mean()) if len(q_r) else np.nan,
        }
        out.append(row)

    df = pd.DataFrame(out)

    if not fills.empty:
        # join fills to regimes via t_index
        f = fills.copy()
        f["regime"] = q.loc[f["t_index"], "regime"].values
        agg = f.groupby("regime")["slippage_bps"].agg(["mean", lambda s: s.quantile(0.95)]).reset_index()
        agg.columns = ["regime", "avg_slippage_bps", "p95_slippage_bps"]
        df = df.merge(agg, on="regime", how="left")

    return df

def save_plots(quotes: pd.DataFrame, fills: pd.DataFrame, out_dir: str):
    # Spread time series
    plt.figure()
    plt.plot(quotes["timestamp"], quotes["spread_bps"])
    plt.xlabel("time")
    plt.ylabel("spread (bps)")
    plt.title("EUR/USD Simulated Spread (bps)")
    plt.tight_layout()
    plt.savefig(f"{out_dir}/spread_bps.png")
    plt.close()

    # Liquidity time series
    plt.figure()
    plt.plot(quotes["timestamp"], quotes["liquidity"])
    plt.xlabel("time")
    plt.ylabel("liquidity (proxy)")
    plt.title("EUR/USD Liquidity Proxy over Time")
    plt.tight_layout()
    plt.savefig(f"{out_dir}/liquidity.png")
    plt.close()

    if fills.empty:
        return

    # Slippage histogram
    plt.figure()
    plt.hist(fills["slippage_bps"], bins=40)
    plt.xlabel("slippage (bps)")
    plt.ylabel("count")
    plt.title("Execution Slippage Distribution (bps)")
    plt.tight_layout()
    plt.savefig(f"{out_dir}/slippage_hist.png")
    plt.close()

    # Slippage vs size
    plt.figure()
    plt.scatter(fills["size"], fills["slippage_bps"], s=8)
    plt.xlabel("order size")
    plt.ylabel("slippage (bps)")
    plt.title("Slippage vs Order Size")
    plt.tight_layout()
    plt.savefig(f"{out_dir}/slippage_vs_size.png")
    plt.close()
