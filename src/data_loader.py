import os
import pandas as pd
import yfinance as yf

def _cache_path(data_dir: str, symbol: str, interval: str, period: str) -> str:
    safe_symbol = symbol.replace("=", "").replace("^", "").replace("/", "").replace(" ", "")
    return os.path.join(data_dir, f"{safe_symbol}_{interval}_{period}.csv")

def fetch_fx_from_yfinance(symbol: str, interval: str, period: str) -> pd.DataFrame:
    """
    Returns DataFrame with columns: timestamp, mid.
    Robust to yfinance returning MultiIndex columns.
    Uses Close as mid proxy.
    """
    df = yf.download(
        tickers=symbol,
        interval=interval,
        period=period,
        auto_adjust=False,
        progress=False,
        group_by="column",
        threads=True,
    )

    if df is None or df.empty:
        raise RuntimeError(
            f"yfinance returned no data for {symbol} ({interval}, {period}). "
            "Try interval='5m' or period='5d'."
        )

    # Flatten MultiIndex columns if present (e.g., ('Close','EURUSD=X') -> 'Close')
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]

    df = df.reset_index()

    ts_col = "Datetime" if "Datetime" in df.columns else ("Date" if "Date" in df.columns else None)
    if ts_col is None:
        raise ValueError(f"No timestamp column found. Columns={list(df.columns)}")

    if "Close" not in df.columns:
        raise ValueError(f"No 'Close' column found after flattening. Columns={list(df.columns)}")

    out = df[[ts_col, "Close"]].rename(columns={ts_col: "timestamp", "Close": "mid"}).dropna()
    out["timestamp"] = pd.to_datetime(out["timestamp"])
    out["mid"] = pd.to_numeric(out["mid"], errors="coerce")
    out = out.dropna().sort_values("timestamp").reset_index(drop=True)

    return out

def load_or_fetch_fx(data_dir: str, symbol: str, interval: str, period: str, use_cache: bool = True) -> pd.DataFrame:
    """
    Loads cached CSV if present; otherwise fetches from yfinance and caches it.
    Signature matches simulate.py call exactly.
    """
    os.makedirs(data_dir, exist_ok=True)
    path = _cache_path(data_dir, symbol, interval, period)

    if use_cache and os.path.exists(path):
        df = pd.read_csv(path)
        # Defensive cleanup
        df = df.loc[:, ~df.columns.duplicated()]
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df["mid"] = pd.to_numeric(df["mid"], errors="coerce")
        return df.dropna().sort_values("timestamp").reset_index(drop=True)

    df = fetch_fx_from_yfinance(symbol, interval, period)
    df.to_csv(path, index=False)
    return df
