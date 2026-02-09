import pandas as pd

def execute_orders(quotes: pd.DataFrame, orders: pd.DataFrame, impact_k: float) -> pd.DataFrame:
    if orders.empty:
        return orders.assign(fill_price=None, slippage=None, slippage_bps=None)

    fills = orders.copy()
    fill_prices, slippages, slippages_bps = [], [], []

    for _, o in fills.iterrows():
        q = quotes.loc[int(o["t_index"])]

        ref = q["ask"] if o["side"] == "BUY" else q["bid"]
        # impact ∝ (size/liquidity) * spread
        impact = impact_k * (o["size"] / (q["liquidity"] + 1e-12)) * q["spread"]

        if o["side"] == "BUY":
            fill = ref + impact
            slip = fill - ref
        else:
            fill = ref - impact
            slip = ref - fill  # positive means worse execution

        fill_prices.append(float(fill))
        slippages.append(float(slip))
        slippages_bps.append(float((slip / q["mid"]) * 10_000.0))

    fills["fill_price"] = fill_prices
    fills["slippage"] = slippages
    fills["slippage_bps"] = slippages_bps
    return fills
