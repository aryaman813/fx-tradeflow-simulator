import os
from config import SimConfig
from data_loader import load_or_fetch_fx
from market import Market
from orderflow import generate_orders
from execution import execute_orders
from analytics import summary_table, regime_summary, monitoring_alerts, save_plots

def main():
    cfg = SimConfig()

    os.makedirs(cfg.out_dir, exist_ok=True)
    os.makedirs(cfg.data_dir, exist_ok=True)

    df = load_or_fetch_fx(
        data_dir=cfg.data_dir,
        symbol=cfg.symbol,
        interval=cfg.interval,
        period=cfg.period,
        use_cache=cfg.use_cache
    )

    market = Market(
        base_spread_bps=cfg.base_spread_bps,
        vol_spread_multiplier=cfg.vol_spread_multiplier,
        liquidity_base=cfg.liquidity_base,
        liquidity_sensitivity=cfg.liquidity_sensitivity,
        vol_window=cfg.vol_window
    )
    print(df.head())
    print(df.columns)
    print(type(df["mid"]))

    quotes = market.make_quotes(df)

    orders = generate_orders(
        quotes=quotes,
        avg_orders_per_step=cfg.avg_orders_per_step,
        min_size=cfg.min_size,
        max_size=cfg.max_size,
        seed=cfg.order_seed
    )
    fills = execute_orders(quotes=quotes, orders=orders, impact_k=cfg.impact_k)

    # Save outputs
    quotes.to_csv(f"{cfg.out_dir}/quotes.csv", index=False)
    fills.to_csv(f"{cfg.out_dir}/fills.csv", index=False)

    summary = summary_table(quotes, fills)
    summary.to_csv(f"{cfg.out_dir}/summary.csv", index=False)

    reg = regime_summary(quotes, fills)
    reg.to_csv(f"{cfg.out_dir}/regime_summary.csv", index=False)

    alerts = monitoring_alerts(quotes, spread_bps_threshold=5.0)
    alerts.to_csv(f"{cfg.out_dir}/alerts.csv", index=False)

    save_plots(quotes, fills, cfg.out_dir)

    print("=== Summary ===")
    print(summary.to_string(index=False))
    print("\n=== Regime Summary ===")
    print(reg.to_string(index=False))
    print(f"\nSaved outputs to: {cfg.out_dir}/")

if __name__ == "__main__":
    main()
