"""Monte Carlo valuation of ASML.

Run from the project root:  python scripts/run_asml.py
Outputs: tables printed in the terminal + CSV and PNG files in results/.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dataclasses import replace

from mc_valuation.asml.assumptions import (
    ASML_MARKET,
    ASML_OPERATIONS,
    CORRELATIONS_TO_COMPARE,
    REVENUE_MARGIN_CORRELATION,
    TERMINAL_METHODS,
)
from mc_valuation.asml.comparables import (
    ASML_CONSENSUS,
    ASML_REVENUE_CONSENSUS,
    football_field,
    peer_implied_values,
    peer_table,
)
from mc_valuation.asml.model import cost_of_capital, free_cash_flows, revenue_2030_from_market
from mc_valuation.asml.simulation import (
    central_value,
    central_values,
    export_control_scenarios,
    export_control_table,
    forecast_review,
    implied_value,
    model_bridge,
    regime_table,
    simulate_asml,
    summarize_valuation,
    tornado_table,
)
from mc_valuation.assumptions import DEFAULT_SEED

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
ITERATIONS = 1_000_000
BLUE, RED, INK, MUTED, GRID = "#2a78d6", "#e34948", "#0b0b0b", "#898781", "#e1e0d9"

pd.set_option("display.width", 160)
pd.set_option("display.float_format", lambda value: f"{value:,.4f}" if abs(value) < 1 else f"{value:,.1f}")


def section(title: str) -> None:
    print(f"\n{'=' * 80}\n{title}\n{'=' * 80}")


def central_scenario() -> None:
    section("Central scenario (each driver at its mode or mean)")
    center = central_values()
    revenue_2030 = revenue_2030_from_market(center["wfe_2030"], center["asml_wfe_share"], ASML_MARKET.eur_usd)
    print(f"Revenue 2030 = ${center['wfe_2030'] / 1e9:,.0f}bn WFE × {center['asml_wfe_share']:.0%} ÷ "
          f"{ASML_MARKET.eur_usd:.2f} = €{revenue_2030 / 1e9:,.1f}bn")
    flows = free_cash_flows(revenue_2030, center["gross_margin_2030"], center["opex_ratio"],
                            center["growth_2031"], center["terminal_growth"], center["growth_end_year"])
    table = pd.DataFrame({key: values / 1e9 for key, values in flows.items() if key != "gross_margin"})
    table.insert(1, "gross margin", flows["gross_margin"])
    table.index = [str(year) for year in range(2026, 2026 + len(table))]
    print("Flows in €bn:")
    print(table.to_string())
    table.to_csv(RESULTS_DIR / "asml_central_cash_flows.csv")
    print(f"\nNet cash at 31 December 2025 (leases included): €{ASML_MARKET.net_cash / 1e9:,.2f}bn")
    wacc = float(cost_of_capital(center["risk_free"], center["beta"], center["equity_premium"]))
    print(f"Central WACC: {wacc:.2%}")
    print(f"Value per share, central scenario: €{central_value():,.0f} (share price: €{ASML_MARKET.share_price:,.2f})")
    nopat_per_share = flows["nopat"][1] / ASML_MARKET.shares_outstanding
    print(f"NOPAT per share 2027: €{nopat_per_share:,.1f} (consensus EPS: €{ASML_CONSENSUS.eps[0]:,.2f})")
    print("Revenue, model against consensus (€bn): " + " · ".join(
        f"{year}: {flows['revenue'][year - 2026] / 1e9:,.1f} / {consensus / 1e9:,.1f}"
        for year, consensus in ASML_REVENUE_CONSENSUS.items()))


def simulation() -> pd.DataFrame:
    section(f"Monte Carlo ({ITERATIONS:,} iterations, Revenue–Margin ρ = {REVENUE_MARGIN_CORRELATION:+.1f})")
    results = simulate_asml(ITERATIONS, DEFAULT_SEED, REVENUE_MARGIN_CORRELATION)
    stats = summarize_valuation(results["value_per_share"], ASML_MARKET.share_price)
    print(stats.to_string())
    stats.to_csv(RESULTS_DIR / "asml_summary.csv")
    print("\nRevenue 2030, end of the high-growth period, WACC and terminal value / next-year NOPAT:")
    print(results[["revenue_2030", "growth_end_year", "wacc", "terminal_multiple"]]
          .quantile([0.05, 0.5, 0.95]).to_string())
    return results


def regimes() -> None:
    section("Simulation within each 2030 WFE market regime")
    table = regime_table(ITERATIONS, DEFAULT_SEED, REVENUE_MARGIN_CORRELATION)
    print(table.to_string(index=False))
    table.to_csv(RESULTS_DIR / "asml_regimes.csv", index=False)


def terminal_methods(results: pd.DataFrame) -> pd.DataFrame:
    """Reruns the simulation with an exit-multiple terminal value; returns those scenarios."""
    section("Terminal-value cross-check")
    rows, exit_results = {}, None
    for method in ("value_driver", "exit_multiple"):
        operations = replace(ASML_OPERATIONS, terminal_method=method)
        if method == "value_driver":
            method_results = results
        else:
            method_results = exit_results = simulate_asml(ITERATIONS, DEFAULT_SEED, REVENUE_MARGIN_CORRELATION,
                                                          operations=operations)
        stats = summarize_valuation(method_results["value_per_share"], ASML_MARKET.share_price)
        rows[TERMINAL_METHODS[method]] = {"Value, central scenario": central_value(operations=operations),
                                          **stats[["Mean value per share", "P5", "P50", "P95", "P(value < price)"]]}
    table = pd.DataFrame(rows)
    print(table.to_string())
    table.to_csv(RESULTS_DIR / "asml_terminal_methods.csv")
    return exit_results


def export_controls(results: pd.DataFrame) -> np.ndarray:
    """Stress test: US export controls on China. Returns the scenarios with costs that do not adjust."""
    section("Stress test: China export controls (10% of sales lost from 2027)")
    table = export_control_table(results)
    print(table.to_string(index=False))
    table.to_csv(RESULTS_DIR / "asml_export_controls.csv", index=False)
    center = central_values()
    losses = pd.DataFrame({"Revenue lost": (losses := [0.0, 0.05, 0.10, 0.15, 0.20]),
                           "Value, costs do not adjust": [float(export_control_scenarios(center, x)) for x in losses],
                           "Value, costs adjust": [float(export_control_scenarios(center, x, True)) for x in losses]})
    print("\nCentral value by share of revenue lost:")
    print(losses.to_string(index=False))
    losses.to_csv(RESULTS_DIR / "asml_export_control_losses.csv", index=False)
    return export_control_scenarios(results)


def review() -> None:
    section("Review of the October 2026 forecast, assumptions frozen")
    table = forecast_review(ITERATIONS, DEFAULT_SEED, REVENUE_MARGIN_CORRELATION)
    print(table.to_string())
    table.to_csv(RESULTS_DIR / "asml_forecast_review.csv", header=["Value"])


def relative_valuation(results: pd.DataFrame, exit_results: pd.DataFrame, stressed: np.ndarray) -> pd.DataFrame:
    section("Relative valuation: calendar-2027 multiples (21 December 2026 close) and analyst targets")
    peers = peer_table()
    print(peers.to_string())
    peers.to_csv(RESULTS_DIR / "asml_peers.csv")
    print("\nASML's value per share at peer multiples:")
    print(peer_implied_values().to_string())
    center = central_values()
    cost_of_equity = float(cost_of_capital(center["risk_free"], center["beta"], center["equity_premium"]))
    table = football_field(results["value_per_share"].to_numpy(), exit_results["value_per_share"].to_numpy(),
                           stressed, cost_of_equity)
    print("\nFootball field, € per share:")
    print(table.to_string())
    table.to_csv(RESULTS_DIR / "asml_football_field.csv")
    return table


def bridge() -> None:
    section("From the first version of the model to the current one (central scenario)")
    table = model_bridge()
    print(table.to_string(index=False))
    table.to_csv(RESULTS_DIR / "asml_model_bridge.csv", index=False)


def correlation_effect() -> None:
    section("Effect of the Revenue–Gross margin correlation")
    rows = {}
    for rho in CORRELATIONS_TO_COMPARE:
        stats = summarize_valuation(simulate_asml(ITERATIONS, DEFAULT_SEED, rho)["value_per_share"],
                                    ASML_MARKET.share_price)
        rows[f"ρ = {rho:+.1f}"] = stats[["Mean value per share", "Standard deviation", "P5", "P95",
                                         "P(value < price)", "SE of probability"]]
    table = pd.DataFrame(rows)
    print(table.to_string())
    table.to_csv(RESULTS_DIR / "asml_correlation_comparison.csv")


def sensitivities() -> pd.DataFrame:
    section("Tornado: value per share when one driver moves from its P5 to its P95")
    table = tornado_table()
    print(table.to_string())
    table.to_csv(RESULTS_DIR / "asml_tornado.csv", index=False)

    section("What the share price implies (other drivers at their central value)")
    print(f"Implied revenue 2030: €{implied_value('revenue_2030', 40e9, 300e9) / 1e9:,.0f}bn")
    print(f"Implied revenue growth in 2031: {implied_value('growth_2031', -0.05, 0.60):.1%}")
    print(f"Implied WACC: {implied_value('wacc', 0.04, 0.15):.2%}")
    long_horizon = replace(ASML_OPERATIONS, horizon_years=100)  # room for very long high-growth periods
    print(f"Implied end of the high-growth period: "
          f"{implied_value('growth_end_year', 2031, 2124, operations=long_horizon):.0f}")
    return table


def style_axis(ax: plt.Axes) -> None:
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.set_axisbelow(True)


def plot(results: pd.DataFrame, tornado: pd.DataFrame) -> None:
    values = results["value_per_share"].to_numpy()
    price = ASML_MARKET.share_price
    fig, (ax_hist, ax_tornado) = plt.subplots(2, 1, figsize=(9, 9), gridspec_kw={"height_ratios": [3, 2.5]})

    # Histogram: in red, scenarios where intrinsic value is below the share price. The axis spans
    # P0.1–P99.9, always includes the share price, and the price is a bin edge, so each bar has a single colour.
    lower = min(np.percentile(values, 0.1), price)
    upper = max(np.percentile(values, 99.9), price * 1.05)
    width = (upper - lower) / 100
    edges = price + width * np.arange(np.floor((lower - price) / width), np.ceil((upper - price) / width) + 1)
    counts, edges = np.histogram(values, bins=edges)
    colors = np.where(edges[1:] <= price + width / 2, RED, BLUE)
    ax_hist.bar(edges[:-1], counts / values.size, width=np.diff(edges) * 0.85, align="edge", color=colors)
    ax_hist.axvline(price, color=INK, linewidth=1.2)
    above = ax_hist.get_xaxis_transform()  # x in data units, y as a share of the axis height
    ax_hist.text(price, 1.02, f"price €{price:,.0f}", color=INK, fontsize=9,
                 ha="right" if price < np.median(values) else "left", transform=above)
    for key, value in zip(("P5", "P50", "P95"), np.percentile(values, [5, 50, 95])):
        ax_hist.axvline(value, color=MUTED, linewidth=1)
        ax_hist.text(value, 1.02, key, color=MUTED, fontsize=9, ha="center", transform=above)
    ax_hist.set_title(f"ASML intrinsic value per share   ·   P(value < share price) = {(values < price).mean():.1%}",
                      loc="left", fontsize=10, color=INK, pad=22)
    ax_hist.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=1))
    ax_hist.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"€{x:,.0f}"))
    ax_hist.grid(axis="y", color=GRID, linewidth=0.6)
    style_axis(ax_hist)

    # Tornado: bars from the central value to the value at each driver's P5 and P95.
    center_value = central_value()
    ordered = tornado.iloc[::-1]
    for column in ("Value at P5", "Value at P95"):
        deltas = ordered[column] - center_value
        ax_tornado.barh(ordered["Driver"], deltas, left=center_value, height=0.6,
                        color=np.where(deltas < 0, RED, BLUE))
    ax_tornado.axvline(center_value, color=MUTED, linewidth=1)
    ax_tornado.axvline(price, color=INK, linewidth=1.2)
    price_side, central_side = ("right", "left") if price < center_value else ("left", "right")
    ax_tornado.text(center_value, len(ordered) - 0.5, f" central €{center_value:,.0f} ", color=MUTED, fontsize=8,
                    ha=central_side)
    ax_tornado.text(price, len(ordered) - 0.5, f" price €{price:,.0f} ", color=INK, fontsize=8, ha=price_side)
    ax_tornado.set_title("Sensitivity: each driver from its P5 to its P95, others at the central scenario",
                         loc="left", fontsize=10, color=INK)
    ax_tornado.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"€{x:,.0f}"))
    ax_tornado.grid(axis="x", color=GRID, linewidth=0.6)
    style_axis(ax_tornado)
    ax_tornado.tick_params(axis="y", colors=INK)

    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "asml_valuation.png", dpi=150)
    plt.close(fig)
    print(f"\nChart saved to {RESULTS_DIR / 'asml_valuation.png'}")


def plot_football_field(table: pd.DataFrame) -> None:
    """One bar per method from its low to its high value, a tick at its central value, the price as a line."""
    price = ASML_MARKET.share_price
    ordered = table.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.barh(ordered.index, ordered["High"] - ordered["Low"], left=ordered["Low"], height=0.5, color=BLUE)
    ax.scatter(ordered["Central"], ordered.index, marker="|", s=200, color="white", linewidth=2.5, zorder=3)
    for y, (low, central, high) in enumerate(ordered[["Low", "Central", "High"]].to_numpy()):
        ax.text(low, y, f"€{low:,.0f} ", ha="right", va="center", fontsize=8, color=MUTED)
        ax.text(high, y, f" €{high:,.0f}", ha="left", va="center", fontsize=8, color=MUTED)
        ax.text(central, y + 0.28, f"€{central:,.0f}", ha="center", va="bottom", fontsize=8, color=INK,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8}, zorder=4)
    ax.axvline(price, color=RED, linewidth=1.2)
    ax.set_ylim(-1.0, len(ordered) - 0.3)
    ax.text(price, -0.85, f" share price €{price:,.0f}", color=RED, fontsize=8)
    ax.set_xlim(table["Low"].min() * 0.8, table["High"].max() * 1.1)
    ax.set_title("ASML value per share by method: low to high, white tick = central value", loc="left", fontsize=10, color=INK)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"€{x:,.0f}"))
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    style_axis(ax)
    ax.tick_params(axis="y", colors=INK, labelsize=8)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "asml_football_field.png", dpi=150)
    plt.close(fig)
    print(f"Chart saved to {RESULTS_DIR / 'asml_football_field.png'}")


def main() -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    central_scenario()
    bridge()
    results = simulation()
    regimes()
    correlation_effect()
    exit_results = terminal_methods(results)
    stressed = export_controls(results)
    review()
    field = relative_valuation(results, exit_results, stressed)
    tornado = sensitivities()
    plot(results, tornado)
    plot_football_field(field)


if __name__ == "__main__":
    main()
