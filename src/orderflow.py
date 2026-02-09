import numpy as np
import pandas as pd

def generate_orders(
    quotes: pd.DataFrame,
    avg_orders_per_step: float,
    min_size: float,
    max_size: float,
    seed: int,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    orders = []

    for i, row in quotes.iterrows():
        n = rng.poisson(avg_orders_per_step)
        for _ in range(n):
            side = "BUY" if rng.random() < 0.5 else "SELL"
            # log-uniform sizes
            u = rng.random()
            size = min_size * (max_size / min_size) ** u

            orders.append({
                "t_index": int(i),
                "timestamp": row["timestamp"],
                "side": side,
                "size": float(size),
            })

    return pd.DataFrame(orders)
