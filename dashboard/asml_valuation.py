"""ASML page: three-stage Monte Carlo DCF with editable assumptions (run through Investment_project_NPV.py)."""

from dataclasses import replace

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from mc_valuation.asml.assumptions import (
    ASML_DEFAULT_ITERATIONS,
    ASML_INPUTS,
    ASML_MARKET,
    ASML_OPERATIONS,
    EXPORT_CONTROL_REVENUE_LOSS,
    FIRST_VERSION,
    FOURTH_VERSION,
    REVENUE_MARGIN_CORRELATION,
    SECOND_VERSION,
    THIRD_VERSION,
    TERMINAL_METHODS,
    MarketData,
    OperatingAssumptions,
    UncertainInputs,
)
from mc_valuation.asml.comparables import ASML_REVENUE_CONSENSUS, football_field, peer_table
from mc_valuation.asml.model import cost_of_capital, free_cash_flows, revenue_2030_from_market
from mc_valuation.asml.simulation import (
    DRIVER_LABELS,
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
from mc_valuation.distributions import NormalParams, PertMixture, PertParams

# Capped at 200,000 to stay within the hosted app's memory (run scripts/run_asml.py for one million).
ITERATION_CHOICES = [1_000, 10_000, 50_000, 100_000, 200_000]
BLUE, RED, MUTED, INK = "#2a78d6", "#e34948", "#898781", "#52514e"


@st.cache_data(show_spinner="Running simulation…", max_entries=3)
def run(iterations: int, seed: int, rho: float, inputs: UncertainInputs, operations: OperatingAssumptions,
        market: MarketData) -> pd.DataFrame:
    return simulate_asml(iterations, seed, rho, inputs, operations, market)


@st.cache_data(show_spinner="Running each regime…", max_entries=3)
def run_regimes(iterations: int, seed: int, rho: float, inputs: UncertainInputs, operations: OperatingAssumptions,
                market: MarketData) -> pd.DataFrame:
    return regime_table(iterations, seed, rho, inputs, operations, market)


@st.cache_data(show_spinner="Reviewing the October forecast…")
def run_review() -> pd.Series:
    return forecast_review(200_000, DEFAULT_SEED, REVENUE_MARGIN_CORRELATION)


def driver_format(driver: str, value: float) -> str:
    """Displays a driver value in its natural unit."""
    if driver == "wfe_2030":
        return f"${value / 1e9:,.0f}bn"
    if driver == "revenue_2030":
        return f"€{value / 1e9:,.1f}bn"
    if driver == "growth_end_year":
        return f"{value:.0f}"
    if driver == "beta":
        return f"{value:.2f}"
    return f"{value:.1%}"


def pert_inputs(label: str, params: PertParams, scale: float, step: float, fmt: str, key: str) -> PertParams:
    """Three fields (min / mode / max); `scale` converts the displayed unit (e.g. % or €bn) to the model's unit."""
    st.markdown(f"**{label}** — PERT")
    cols = st.columns(3)
    values = [cols[i].number_input(name, value=float(getattr(params, attr) * scale), step=step, format=fmt, key=f"{key}_{attr}")
              / scale for i, (name, attr) in enumerate((("Min", "minimum"), ("Mode", "mode"), ("Max", "maximum")))]
    return PertParams(*values)


def regime_inputs(mixture: PertMixture) -> PertMixture:
    """One PERT and one probability per 2030 WFE market regime."""
    components, weights = [], []
    for k, (name, weight, pert) in enumerate(zip(mixture.names, mixture.weights, mixture.components)):
        components.append(pert_inputs(f"{name} ($bn)", pert, 1e-9, 5.0, "%.0f", f"regime{k}"))
        weights.append(st.number_input(f"{name}: probability (%)", 0.0, 100.0, weight * 100, 5.0,
                                       key=f"weight{k}") / 100)
    return PertMixture(tuple(components), tuple(weights), mixture.names)


st.title("ASML: what is a share worth?")
st.caption(
    "Three-stage DCF (2026–2030 forecast, a high-growth period of simulated length, terminal value in 2050) with "
    "ten uncertain drivers drawn simultaneously (Gaussian copula). Revenue 2030 = wafer fab equipment (WFE) market × "
    "ASML revenue per $ of WFE. Data: ASML Annual Report 2025 (US GAAP), Q3 2026 results and guidance, SEMI "
    "forecasts, analyst consensus. Market data at the 21 December 2026 close."
)

with st.sidebar:
    st.header("Settings")
    iterations = st.select_slider("Iterations", ITERATION_CHOICES, value=ASML_DEFAULT_ITERATIONS,
                                  format_func=lambda n: f"{n:,}")
    seed = int(st.number_input("Seed", min_value=0, value=DEFAULT_SEED, step=1))
    rho = st.slider("WFE market–Gross margin correlation (ρ)", -0.9, 0.9, REVENUE_MARGIN_CORRELATION, 0.1)
    method = st.radio("Terminal value", list(TERMINAL_METHODS)[:2], format_func=TERMINAL_METHODS.get)
    try:
        with st.expander("WFE market 2030 scenarios"):
            wfe_2030 = regime_inputs(ASML_INPUTS.wfe_2030)
        with st.expander("Operating drivers", expanded=True):
            asml_wfe_share = pert_inputs("ASML revenue per $ of WFE (%)", ASML_INPUTS.asml_wfe_share, 100, 0.5,
                                         "%.1f", "share")
            gross_margin_2030 = pert_inputs("Gross margin 2030 (%)", ASML_INPUTS.gross_margin_2030, 100, 0.5, "%.1f", "m")
            opex_ratio = NormalParams(
                st.number_input("R&D + SG&A / sales, mean (%)", value=ASML_INPUTS.opex_ratio.mean * 100, step=0.5) / 100,
                st.number_input("R&D + SG&A / sales, SD (%)", value=ASML_INPUTS.opex_ratio.sd * 100, step=0.25) / 100)
            growth_2031 = pert_inputs("Revenue growth 2031, fading (%)", ASML_INPUTS.growth_2031,
                                      100, 0.5, "%.1f", "g")
            growth_end_year = pert_inputs("End of the high-growth period (year)", ASML_INPUTS.growth_end_year,
                                          1, 1.0, "%.0f", "end")
            terminal_growth = pert_inputs("Perpetual growth (%)", ASML_INPUTS.terminal_growth, 100, 0.25, "%.2f", "tg")
        with st.expander("Cost of capital (Rf + β × ERP)"):
            risk_free = NormalParams(
                st.number_input("Risk-free rate, mean (%)", value=ASML_INPUTS.risk_free.mean * 100, step=0.1) / 100,
                st.number_input("Risk-free rate, SD (%)", value=ASML_INPUTS.risk_free.sd * 100, step=0.05) / 100)
            beta = pert_inputs("Beta", ASML_INPUTS.beta, 1, 0.05, "%.2f", "b")
            equity_premium = pert_inputs("Equity risk premium (%)", ASML_INPUTS.equity_premium, 100, 0.25, "%.2f", "erp")
        if growth_end_year.maximum > 2025 + ASML_OPERATIONS.horizon_years:
            raise ValueError(f"The high-growth period must end by {2025 + ASML_OPERATIONS.horizon_years}.")
        inputs = UncertainInputs(wfe_2030=wfe_2030, asml_wfe_share=asml_wfe_share,
                                 gross_margin_2030=gross_margin_2030, opex_ratio=opex_ratio, growth_2031=growth_2031,
                                 growth_end_year=growth_end_year, terminal_growth=terminal_growth,
                                 risk_free=risk_free, beta=beta, equity_premium=equity_premium)
        with st.expander("Operating assumptions"):
            operations = replace(
                ASML_OPERATIONS,
                terminal_method=method,
                revenue_first_year=st.number_input("Revenue 2026 (€bn)", value=ASML_OPERATIONS.revenue_first_year / 1e9,
                                                   step=0.5) * 1e9,
                revenue_second_year=st.number_input("Revenue 2027, analyst consensus (€bn)",
                                                    value=ASML_OPERATIONS.revenue_second_year / 1e9, step=0.5) * 1e9,
                tax_rate=st.number_input("Tax rate (%)", value=ASML_OPERATIONS.tax_rate * 100, step=0.5) / 100,
                capex_rate=st.number_input("Capex / sales (%)", value=ASML_OPERATIONS.capex_rate * 100, step=0.5) / 100,
                terminal_ronic=st.number_input("Return on new invested capital, perpetuity (%)",
                                               value=ASML_OPERATIONS.terminal_ronic * 100, step=5.0) / 100,
                exit_multiple=st.number_input("Exit multiple (EV / next-year NOPAT)",
                                              value=ASML_OPERATIONS.exit_multiple, step=1.0),
                mid_year_discounting=st.checkbox("Mid-year discounting", value=ASML_OPERATIONS.mid_year_discounting),
            )
        with st.expander("Market and balance sheet"):
            market = replace(
                ASML_MARKET,
                share_price=st.number_input("Share price (€)", value=ASML_MARKET.share_price, step=10.0),
                eur_usd=st.number_input("EUR/USD ($ per €)", value=ASML_MARKET.eur_usd, step=0.01, format="%.2f"),
            )
            st.caption(f"Net cash at 31 Dec 2025 (cash − debt − leases): €{market.net_cash / 1e9:,.2f}bn · "
                       f"{market.shares_outstanding / 1e6:,.1f}m shares")
    except ValueError as error:
        st.error(str(error))
        st.stop()

lowest_wacc = risk_free.mean - 4 * risk_free.sd + beta.minimum * equity_premium.minimum
if lowest_wacc <= terminal_growth.maximum:
    st.error("Drawn WACC values could fall below perpetual growth: raise the cost of capital or lower growth.")
    st.stop()

results = run(iterations, seed, rho, inputs, operations, market)
values = results["value_per_share"].to_numpy()
stats = summarize_valuation(values, market.share_price)
center = central_values(inputs)
center_value = central_value(inputs, operations, market)
center_wacc = float(cost_of_capital(center["risk_free"], center["beta"], center["equity_premium"]))
center_revenue = float(revenue_2030_from_market(center["wfe_2030"], center["asml_wfe_share"], market.eur_usd))

controls_value = float(export_control_scenarios(center, operations=operations, market=market))
cols = [*st.columns(4), *st.columns(4)]  # two rows, so that no figure is cut on a laptop
cols[0].metric("Share price", f"€{market.share_price:,.0f}")
cols[1].metric("Central value", f"€{center_value:,.0f}",
               help="Each driver at its mode (PERT; most likely regime for the market) or mean (Normal).")
cols[2].metric("With export controls", f"€{controls_value:,.0f}",
               help=f"Central value if US export controls on China remove {EXPORT_CONTROL_REVENUE_LOSS:.0%} of sales from "
                    "2027 and costs do not adjust. See the Export controls tab.")
cols[3].metric("P(value < price)", f"{stats['P(value < price)']:.1%}",
               help=f"Without new export controls. SE of probability: {stats['SE of probability'] * 100:.2f} pt")
cols[4].metric("P5", f"€{stats['P5']:,.0f}")
cols[5].metric("P50", f"€{stats['P50']:,.0f}")
cols[6].metric("P95", f"€{stats['P95']:,.0f}")
cols[7].metric("Mean", f"€{stats['Mean value per share']:,.0f}", help=f"SE of mean: €{stats['SE of mean']:.2f}")
wacc_p5, wacc_p95 = np.percentile(results["wacc"], [5, 95])
multiple_p5, multiple_p95 = np.percentile(results["terminal_multiple"], [5, 95])
revenue_p5, revenue_p95 = np.percentile(results["revenue_2030"], [5, 95]) / 1e9
st.caption(f"{iterations:,} iterations · revenue 2030 P5–P95: €{revenue_p5:,.0f}–{revenue_p95:,.0f}bn (central "
           f"€{center_revenue / 1e9:,.1f}bn) · WACC P5–P95: {wacc_p5:.1%}–{wacc_p95:.1%} · terminal value / next-year "
           f"NOPAT implied by the value-driver formula, P5–P95: {multiple_p5:.1f}x–{multiple_p95:.1f}x · value per "
           "share at 31 December 2025, rolled forward to the share-price date at the cost of capital, minus the "
           "dividends paid since.")

(tab_distribution, tab_controls, tab_relative, tab_tornado, tab_implied, tab_flows, tab_comparison) = st.tabs(
    ["Distribution", "Export controls", "Football field", "Tornado chart", "What the price implies", "Cash flows",
     "Track record"])

with tab_distribution:
    lower = min(np.percentile(values, 0.1), market.share_price)
    upper = max(np.percentile(values, 99.9), market.share_price * 1.05)
    edges = np.linspace(lower, upper, 101)
    counts, edges = np.histogram(values, bins=edges)
    fig = go.Figure(go.Bar(
        x=(edges[:-1] + edges[1:]) / 2, y=counts / values.size, width=np.diff(edges) * 0.9,
        marker_color=np.where(edges[:-1] < market.share_price, RED, BLUE),
        customdata=np.column_stack([edges[:-1], edges[1:]]),
        hovertemplate="Value between €%{customdata[0]:,.0f} and €%{customdata[1]:,.0f}<br>"
                      "%{y:.2%} of scenarios<extra></extra>",
    ))
    fig.add_vline(x=market.share_price, line_width=2, line_color=INK,
                  annotation_text=f"Price €{market.share_price:,.0f}", annotation_position="top left")
    for key in ("P5", "P50", "P95"):
        fig.add_vline(x=stats[key], line_width=1, line_color=MUTED, annotation_text=key,
                      annotation_position="top right", annotation_font_color=MUTED)
    fig.update_layout(height=420, margin=dict(t=30, b=10, l=10, r=10), showlegend=False,
                      xaxis_title="Value per share (€) — red: below the share price, blue: above",
                      yaxis_title="Share of scenarios")
    fig.update_xaxes(tickformat=",.0f")
    fig.update_yaxes(tickformat=".1%")
    st.plotly_chart(fig, width="stretch")

    st.subheader("By 2030 WFE market regime")
    regimes = run_regimes(min(iterations, 50_000), seed, rho, inputs, operations, market)
    st.dataframe(regimes.style.format({"Probability": "{:.0%}", "Mean revenue 2030 (€bn)": "€{:,.1f}bn",
                                       "Mean value per share": "€{:,.0f}", "P(value < price)": "{:.1%}"}),
                 hide_index=True, width="stretch")
    st.caption("Each regime simulated on its own (up to 50,000 iterations), all other drivers unchanged. "
               "WFE 2030 shown as min / mode / max.")

with tab_controls:
    st.subheader("What if China sales are cut?")
    st.markdown(
        "On 21 December 2026 the US Congress passed the MATCH Act, which now awaits the President's signature. It would "
        "require licences, normally denied, to sell immersion DUV machines to China or to service them. ASML expects China to "
        "be about 20% of 2026 sales, and analysts estimate that about half is exposed.")
    left, right = st.columns(2)
    loss = left.slider("Sales lost from 2027 (%)", 0, 25, int(EXPORT_CONTROL_REVENUE_LOSS * 100), 1) / 100
    costs_adjust = right.checkbox("R&D and SG&A shrink with sales", value=False)
    stressed = export_control_scenarios(results, loss, costs_adjust, operations, market)
    losses = np.linspace(0, 0.25, 26)
    curve = [float(export_control_scenarios(center, x, costs_adjust, operations, market)) for x in losses]
    chosen = float(export_control_scenarios(center, loss, costs_adjust, operations, market))
    left.metric("Central value", f"€{chosen:,.0f}", delta=f"{chosen / center_value - 1:+.1%} against no controls", delta_color="off")
    right.metric("P(value < price)", f"{(stressed < market.share_price).mean():.1%}")
    fig = go.Figure(go.Scatter(x=losses, y=curve, mode="lines", line=dict(color=BLUE, width=2),
                               hovertemplate="%{x:.0%} of sales lost<br>€%{y:,.0f} per share<extra></extra>"))
    fig.add_trace(go.Scatter(x=[loss], y=[chosen], mode="markers", marker=dict(color=BLUE, size=10), hoverinfo="skip"))
    fig.add_hline(y=market.share_price, line_width=2, line_color=RED,
                  annotation_text=f"Price €{market.share_price:,.0f}", annotation_position="top right")
    fig.update_layout(height=320, margin=dict(t=30, b=10, l=10, r=10), showlegend=False,
                      xaxis_title="Share of sales lost from 2027", yaxis_title="Central value per share (€)")
    fig.update_xaxes(tickformat=".0%")
    fig.update_yaxes(tickformat=",.0f")
    st.plotly_chart(fig, width="stretch")
    table = export_control_table(results, inputs, EXPORT_CONTROL_REVENUE_LOSS, operations, market)
    st.dataframe(table.style.format({**{c: "€{:,.0f}" for c in ("Central value", "Mean value per share", "P5", "P50", "P95")},
                                     "P(value < price)": "{:.1%}"}), hide_index=True, width="stretch")
    st.caption(f"Table: {EXPORT_CONTROL_REVENUE_LOSS:.0%} of sales lost. This is a stress test, not a forecast: some of the lost machines "
               "could be sold elsewhere, since ASML expects demand to exceed its supply in 2027 and 2028.")

with tab_tornado:
    table = tornado_table(inputs, operations, market)
    ordered = table.iloc[::-1]
    fig = go.Figure()
    for column in ("Value at P5", "Value at P95"):
        deltas = ordered[column] - center_value
        fig.add_trace(go.Bar(y=ordered["Driver"], x=deltas, base=center_value, orientation="h",
                             marker_color=np.where(deltas < 0, RED, BLUE), customdata=ordered[column],
                             hovertemplate="%{y}<br>" + column + ": €%{customdata:,.0f}<extra></extra>"))
    fig.add_vline(x=center_value, line_width=1, line_color=MUTED, annotation_text="central",
                  annotation_position="top left")
    fig.add_vline(x=market.share_price, line_width=2, line_color=INK, annotation_text="price",
                  annotation_position="top right")
    fig.update_layout(barmode="overlay", height=440, margin=dict(t=30, b=10, l=10, r=10), showlegend=False,
                      xaxis_title="Value per share (€)")
    fig.update_xaxes(tickformat=",.0f")
    st.plotly_chart(fig, width="stretch")
    st.caption("Each driver moves from its P5 to its P95, the others staying at the central scenario "
               "(red = lower value, blue = higher value). One driver at a time, without correlation.")
    shown = table.copy()
    driver_keys = {label: key for key, label in DRIVER_LABELS.items()}
    for column in ("Driver P5", "Driver P95"):
        shown[column] = [driver_format(driver_keys[driver], v) for driver, v in zip(shown["Driver"], shown[column])]
    st.dataframe(shown.style.format({"Value at P5": "€{:,.0f}", "Value at P95": "€{:,.0f}", "Swing": "€{:,.0f}"}),
                 hide_index=True, width="stretch")

with tab_implied:
    st.subheader("Which value of each driver exactly justifies the share price?")
    center_with_wacc = {**center, "wacc": center_wacc, "revenue_2030": center_revenue}
    long_horizon = replace(operations, horizon_years=100)  # room for very long high-growth periods
    searches = {
        "revenue_2030": (20e9, 400e9, operations),
        "growth_2031": (-0.10, 0.80, operations),
        "growth_end_year": (2031, 2124, long_horizon),
        "wacc": (terminal_growth.mode + 0.001, 0.30, operations),
    }
    rows = []
    for driver, (lower_bound, upper_bound, search_operations) in searches.items():
        try:
            implied = driver_format(driver, implied_value(driver, lower_bound, upper_bound, inputs,
                                                          search_operations, market))
        except ValueError:
            implied = "outside the search range"
        rows.append({"Driver": DRIVER_LABELS[driver], "Central value": driver_format(driver, center_with_wacc[driver]),
                     "Implied value": implied})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("Reverse DCF: `scipy.optimize.brentq` searches for the driver value that equates the value per share "
               "with the share price, the other drivers staying at their central value.")

with tab_relative:
    st.subheader("Cross-check: DCF, peer multiples and analyst targets")
    by_method = {method: results if method == operations.terminal_method else
                 run(iterations, seed, rho, inputs, replace(operations, terminal_method=method), market)
                 for method in ("value_driver", "exit_multiple")}
    field = football_field(by_method["value_driver"]["value_per_share"].to_numpy(),
                           by_method["exit_multiple"]["value_per_share"].to_numpy(),
                           export_control_scenarios(by_method["value_driver"], operations=replace(
                               operations, terminal_method="value_driver"), market=market), center_wacc, market)
    ordered = field.iloc[::-1]
    fig = go.Figure(go.Bar(
        y=ordered.index, x=ordered["High"] - ordered["Low"], base=ordered["Low"], orientation="h",
        marker_color=BLUE, customdata=ordered[["Low", "Central", "High"]].to_numpy(),
        hovertemplate="%{y}<br>Low €%{customdata[0]:,.0f} · central €%{customdata[1]:,.0f} · "
                      "high €%{customdata[2]:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(y=ordered.index, x=ordered["Central"], mode="markers",
                             marker=dict(symbol="line-ns-open", size=20, color="white", line_width=3),
                             hoverinfo="skip"))
    fig.add_vline(x=market.share_price, line_width=2, line_color=RED)
    fig.add_annotation(x=market.share_price, y=1, yref="paper", yanchor="bottom", showarrow=False,
                       text=f"Price €{market.share_price:,.0f}")
    fig.update_layout(height=430, margin=dict(t=30, b=10, l=10, r=10), showlegend=False,
                      xaxis_title="Value per share (€)")
    fig.update_xaxes(tickformat=",.0f")
    st.plotly_chart(fig, width="stretch")
    st.caption("DCFs: P5 / P50 / P95 of the simulation. Peers: lowest / median / highest of six equipment makers, on calendar-2027 "
               "consensus. Analyst targets: low / median / high, converted to €, discounted one year, collected before the vote on "
               "export controls.")
    st.markdown("**Trading multiples, calendar 2027, 21 December 2026 close**")
    peers = peer_table()
    st.dataframe(peers.style.format("{:.1f}x").format("{:+.0%}", subset=pd.IndexSlice[[peers.index[-1]], :]), width="stretch")

with tab_comparison:
    st.subheader("Was the October forecast any good?")
    review = run_review()
    left, middle, right = st.columns(3)
    left.metric("Price, 15 October", f"€{review['Share price, 15 October 2026']:,.0f}")
    middle.metric("Price, 21 December", f"€{review['Share price, 21 December 2026']:,.0f}",
                  delta=f"{review['Share price change']:.1%}")
    right.metric("October median, rolled forward", f"€{review['October model rolled forward: P50']:,.0f}")
    st.markdown(
        f"The October model gave a {review['P(value < price), as published in October']:.1%} probability that the share was worth less than its price: "
        "slightly expensive. The price then fell. With the October assumptions left untouched, the new price sits at the "
        f"{review['October model rolled forward: P(value < new price)']:.0%} mark of the distribution, inside the P5–P95 range. Two months "
        "and one price say little about a long-term valuation; the point is that the forecast is on record.")
    st.subheader("From the first version of the model to the current one")
    bridge = model_bridge(inputs, operations, market)
    st.dataframe(bridge.style.format({"Value per share": "€{:,.0f}", "Change": "{:+,.0f}"}, na_rep="—"),
                 hide_index=True, width="stretch")
    keys = ["Value, central scenario", "Mean value per share", "P5", "P50", "P95", "P(value < price)"]
    comparison = pd.DataFrame({
        "First version (1,000,000 iterations)": [FIRST_VERSION["results"][key] for key in keys],
        "Second version (1,000,000 iterations)": [SECOND_VERSION["results"][key] for key in keys],
        "Third version (1,000,000 iterations)": [THIRD_VERSION["results"][key] for key in keys],
        "Fourth version (1,000,000 iterations)": [FOURTH_VERSION["results"][key] for key in keys],
        f"Current model ({iterations:,} iterations)": [center_value, stats["Mean value per share"], stats["P5"],
                                                       stats["P50"], stats["P95"], stats["P(value < price)"]],
    }, index=keys)
    st.dataframe(comparison.apply(lambda row: row.map(
        (lambda v: f"{v:.1%}") if row.name == "P(value < price)" else (lambda v: f"€{v:,.0f}")), axis=1),
        width="stretch")
    st.caption("The first version assumed ASML would be a mature company by 2035. The second extended the fade to "
               "2040, tied terminal reinvestment to the return on new capital, built the WACC from its components "
               "and used three revenue regimes. The third discounted at mid-year, anchored 2027 on the analyst "
               "consensus, simulated how long the technology lead keeps growth high, and built 2030 revenue from "
               "the WFE market and ASML's share of it. The fourth added the Q3 2026 results. The current model "
               "moves the beta to the middle of its range, corrects the discounting of the exit multiple and updates the market "
               "data. The first three versions compare with the 2 October share price (€1,653), the fourth with 15 October "
               "(€1,464), the current one with 21 December (€1,295).")

with tab_flows:
    flows = free_cash_flows(center_revenue, center["gross_margin_2030"], center["opex_ratio"],
                            center["growth_2031"], center["terminal_growth"], center["growth_end_year"], operations)
    table = pd.DataFrame({"Revenue (€bn)": flows["revenue"] / 1e9,
                          "Gross margin": flows["gross_margin"],
                          "EBIT (€bn)": flows["ebit"] / 1e9,
                          "NOPAT (€bn)": flows["nopat"] / 1e9,
                          "Capex (€bn)": flows["capex"] / 1e9,
                          "Working capital (€bn)": flows["working_capital"] / 1e9,
                          "FCF (€bn)": flows["fcf"] / 1e9},
                         index=[str(year) for year in range(2026, 2026 + operations.horizon_years)])
    st.dataframe(table.style.format("{:,.2f}").format("{:.1%}", subset=["Gross margin"]), width="stretch")
    st.caption("Model against the December 2026 analyst consensus for revenue: " + " · ".join(
        f"{year}: €{flows['revenue'][year - 2026] / 1e9:,.1f}bn against €{value / 1e9:,.1f}bn"
        for year, value in ASML_REVENUE_CONSENSUS.items()) + ".")
    st.download_button("Download scenarios (CSV, first 100,000 rows)",
                       results.head(100_000).to_csv(index=False).encode("utf-8"),
                       file_name="asml_scenarios.csv", mime="text/csv")
