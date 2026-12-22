"""Tests of the ASML valuation."""

from dataclasses import replace

import numpy as np
import pytest

from mc_valuation.asml.assumptions import (
    ASML_INPUTS,
    ASML_MARKET,
    ASML_OPERATIONS,
    FIRST_VERSION,
    FOURTH_VERSION,
    SECOND_VERSION,
    THIRD_VERSION,
)
from mc_valuation.asml.comparables import (
    ANALYST_TARGETS_USD,
    ASML_CONSENSUS,
    PEERS,
    analyst_targets_today,
    football_field,
    peer_implied_values,
    peer_table,
)
from mc_valuation.asml.model import (
    cost_of_capital,
    enterprise_value,
    fade_weights,
    free_cash_flows,
    ramp,
    revenue_2030_from_market,
    revenue_path,
    terminal_multiple,
    terminal_value,
)
from mc_valuation.asml.simulation import (
    central_value,
    central_values,
    correlation_matrix,
    export_control_scenarios,
    export_control_table,
    forecast_review,
    implied_value,
    model_bridge,
    simulate_asml,
    summarize_valuation,
    value_scenarios,
)
from mc_valuation.distributions import PertMixture, PertParams, mixture_cdf, mixture_ppf


def test_net_cash_from_balance_sheet() -> None:
    # €13,321.9m cash and short-term investments − €4,390.9m debt − €251.4m leases (31 December 2025).
    assert ASML_MARKET.net_cash == pytest.approx(8_679.6e6)


def test_revenue_path_hits_guidance_consensus_and_target() -> None:
    path = revenue_path(np.array([75e9]), np.array([0.08]), np.array([0.025]), np.array([2042]))
    assert path.shape == (1, ASML_OPERATIONS.horizon_years)
    assert path[0, 0] == pytest.approx(ASML_OPERATIONS.revenue_first_year)  # 2026 = guidance midpoint
    assert path[0, 1] == pytest.approx(ASML_OPERATIONS.revenue_second_year)  # 2027 = analyst consensus
    assert path[0, ASML_OPERATIONS.years_to_target - 1] == pytest.approx(75e9)  # 2030 = driver
    assert path[0, 5] == pytest.approx(75e9 * 1.08)  # 2031 grows at the full driver rate
    growth_2028_2030 = path[0, 2:5] / path[0, 1:4] - 1
    assert np.allclose(growth_2028_2030, growth_2028_2030[0])  # constant growth from 2027 to 2030


def test_revenue_path_without_consensus_anchor() -> None:
    no_anchor = replace(ASML_OPERATIONS, revenue_second_year=None)
    path = revenue_path(75e9, 0.08, 0.025, 2042, no_anchor)
    growth_2027_2030 = path[1:5] / path[:4] - 1
    assert np.allclose(growth_2027_2030, (75e9 / ASML_OPERATIONS.revenue_first_year) ** 0.25 - 1)


def test_growth_fades_to_terminal_growth_by_the_end_year() -> None:
    path = revenue_path(np.array([75e9]), np.array([0.10]), np.array([0.025]), np.array([2040]))[0]
    growth = path[5:] / path[4:-1] - 1  # 2031 → 2050
    fade = growth[:10]  # 2031–2040
    assert np.all(np.diff(fade) < 0)
    assert fade[-1] == pytest.approx(0.025 + (0.10 - 0.025) / 10)  # last fade step, in 2040
    assert np.allclose(growth[10:], 0.025)  # perpetual growth from 2041


def test_fade_weights_handle_fractional_years_and_reject_early_ends() -> None:
    weights = fade_weights(2032.5)  # fade of 2.5 years: 1, 0.6, 0.2, then 0
    assert weights[:4] == pytest.approx([1.0, 0.6, 0.2, 0.0])
    with pytest.raises(ValueError):
        fade_weights(2030)


def test_revenue_2030_from_market() -> None:
    # $220bn of WFE × 38% ÷ 1.15 $ per € = €72.7bn.
    assert revenue_2030_from_market(220e9, 0.38, 1.15) == pytest.approx(72.696e9, rel=1e-4)


def test_margin_ramp_reaches_target_and_stays_flat() -> None:
    path = ramp(0.55, np.array([0.59]))[0]
    assert path[0] == pytest.approx(0.55)
    assert np.allclose(path[ASML_OPERATIONS.years_to_target - 1:], 0.59)


def test_first_year_consistent_with_guidance() -> None:
    center = central_values()
    revenue_2030 = revenue_2030_from_market(center["wfe_2030"], center["asml_wfe_share"], ASML_MARKET.eur_usd)
    flows = free_cash_flows(revenue_2030, center["gross_margin_2030"], center["opex_ratio"],
                            center["growth_2031"], center["terminal_growth"], center["growth_end_year"])
    # 2026: €44.5bn of sales at 56% gross margin and 13.9% opex ⇒ operating margin of 42.1%
    # (39.6% over the first nine months, 44.4% in Q3).
    assert flows["ebit"][0] / flows["revenue"][0] == pytest.approx(0.421)


def test_cost_of_capital_is_capm() -> None:
    assert cost_of_capital(0.036, 1.2, 0.0425) == pytest.approx(0.087)


def test_value_driver_formula() -> None:
    # Without growth there is no reinvestment: the terminal value is a plain perpetuity of NOPAT.
    assert terminal_multiple(0.08, 0.0) == pytest.approx(1 / 0.08)
    # With RONIC = WACC, growth creates no value: the multiple equals the no-growth multiple.
    at_cost = replace(ASML_OPERATIONS, terminal_ronic=0.08)
    assert terminal_multiple(0.08, 0.03, at_cost) == pytest.approx(1 / 0.08)


def test_terminal_value_methods() -> None:
    flows = {"nopat": np.array([[100.0]]), "fcf": np.array([[90.0]])}
    exit_ops = replace(ASML_OPERATIONS, terminal_method="exit_multiple", exit_multiple=20.0)
    assert terminal_value(flows, 0.08, 0.02, exit_ops)[0] == pytest.approx(100 * 1.02 * 20)
    gordon = replace(ASML_OPERATIONS, terminal_method="gordon_fcf")
    assert terminal_value(flows, 0.08, 0.02, gordon)[0] == pytest.approx(90 * 1.02 / 0.06)


def test_enterprise_value_of_a_growing_perpetuity() -> None:
    wacc, growth = 0.08, 0.02
    fcf = 100 * (1 + growth) ** np.arange(10)
    terminal = fcf[-1] * (1 + growth) / (wacc - growth)
    assert enterprise_value(fcf[np.newaxis, :], terminal, np.array([wacc]))[0] == pytest.approx(100 / (wacc - growth))
    # Mid-year: every flow arrives six months earlier, worth (1 + WACC)^0.5 more.
    mid_year = enterprise_value(fcf[np.newaxis, :], terminal, np.array([wacc]), mid_year=True)[0]
    assert mid_year == pytest.approx(100 / (wacc - growth) * np.sqrt(1 + wacc))


def test_exit_multiple_is_discounted_at_year_end() -> None:
    # The flows move forward by six months, the exit price does not.
    fcf, wacc = np.zeros((1, 25)), np.array([0.08])
    assert enterprise_value(fcf, 1_000.0, wacc, mid_year=True, mid_year_terminal=False)[0] == pytest.approx(1_000 / 1.08**25)
    exit_ops = replace(ASML_OPERATIONS, terminal_method="exit_multiple")
    assert central_value(operations=exit_ops) == pytest.approx(1_564.9, abs=0.1)


def test_wacc_below_growth_is_rejected() -> None:
    with pytest.raises(ValueError):
        terminal_multiple(0.02, 0.025)


def test_earlier_versions_are_reproduced() -> None:
    # First version (10 years, Gordon growth on the 2035 FCF, WACC 9%): €1,068. Second version (fade to 2040,
    # value-driver terminal value, WACC 8.7%, end-of-year discounting): €1,210. Third version (revenue from the
    # WFE market, high growth to 2042, mid-year discounting, before the Q3 2026 results): €1,274. Fourth version (Q3
    # 2026 results, 15 October 2026 market data): €1,428.
    for version in (FIRST_VERSION, SECOND_VERSION, THIRD_VERSION, FOURTH_VERSION):
        value = value_scenarios(version["central_drivers"], version["operations"], version["market"])
        assert float(value) == pytest.approx(version["results"]["Value, central scenario"], abs=0.5)
    bridge = model_bridge()
    assert bridge["Value per share"].iloc[0] == pytest.approx(1_068.3, abs=0.1)
    assert bridge["Value per share"].iloc[-1] == pytest.approx(central_value())


def test_mixture_weights_and_inverse() -> None:
    mixture = PertMixture((PertParams(0, 1, 2), PertParams(10, 11, 12)), (0.3, 0.7), ("low", "high"))
    assert mixture.mean == pytest.approx(0.3 * 1 + 0.7 * 11)
    assert mixture.mode == 11  # mode of the most likely regime
    assert mixture_cdf(np.array([5.0]), mixture)[0] == pytest.approx(0.3)  # all of the low regime lies below 5
    probabilities = np.array([0.1, 0.5, 0.9])
    assert mixture_cdf(mixture_ppf(probabilities, mixture), mixture) == pytest.approx(probabilities, abs=1e-4)
    with pytest.raises(ValueError):
        PertMixture((PertParams(0, 1, 2),), (0.5,), ("only",))


def test_value_per_share_is_vectorized_and_increasing_in_revenue() -> None:
    center = central_values()
    values = value_scenarios({**center, "revenue_2030": np.array([60e9, 90e9])})
    assert values.shape == (2,)
    assert values[1] > values[0] > 0


def test_longer_high_growth_period_adds_value() -> None:
    values = value_scenarios({**central_values(), "growth_end_year": np.array([2036, 2042, 2050])})
    assert np.all(np.diff(values) > 0)


def test_simulation_correlation_and_reproducibility() -> None:
    first = simulate_asml(200_000, seed=3, revenue_margin_correlation=0.5)
    second = simulate_asml(200_000, seed=3, revenue_margin_correlation=0.5)
    assert first.equals(second)
    achieved = np.corrcoef(first["wfe_2030"], first["gross_margin_2030"])[0, 1]
    assert achieved == pytest.approx(0.5, abs=0.04)  # PERT and mixture transformations slightly attenuate ρ
    assert np.corrcoef(first["beta"], first["wfe_2030"])[0, 1] == pytest.approx(0, abs=0.01)
    assert first["wfe_2030"].mean() == pytest.approx(ASML_INPUTS.wfe_2030.mean, rel=0.005)
    # WFE and ASML's share are independent, so E[revenue] = E[WFE] × E[share] ÷ EUR/USD.
    expected_revenue = ASML_INPUTS.wfe_2030.mean * ASML_INPUTS.asml_wfe_share.mean / ASML_MARKET.eur_usd
    assert first["revenue_2030"].mean() == pytest.approx(expected_revenue, rel=0.005)
    assert first["growth_end_year"].mean() == pytest.approx(ASML_INPUTS.growth_end_year.mean, abs=0.05)


def test_correlation_matrix_is_valid() -> None:
    matrix = correlation_matrix(0.8)
    assert np.allclose(matrix, matrix.T)
    assert np.linalg.eigvalsh(matrix).min() > 0


def test_summary_probability() -> None:
    stats = summarize_valuation(np.array([1_000.0, 2_000.0, 1_500.0, 1_700.0]), share_price=1_653.0)
    assert stats["P(value < price)"] == pytest.approx(0.5)


def test_implied_value_reproduces_share_price() -> None:
    implied_wacc = implied_value("wacc", 0.04, 0.15)
    value = value_scenarios({**central_values(), "wacc": implied_wacc})
    assert float(value) == pytest.approx(ASML_MARKET.share_price, abs=1e-6)
    long_horizon = replace(ASML_OPERATIONS, horizon_years=100)
    implied_end = implied_value("growth_end_year", 2031, 2124, operations=long_horizon)
    value = value_scenarios({**central_values(), "growth_end_year": implied_end}, long_horizon)
    assert float(value) == pytest.approx(ASML_MARKET.share_price, abs=1e-6)


def test_peer_multiples_are_calendarised() -> None:
    lam = next(peer for peer in PEERS if peer.name == "Lam Research")
    assert lam.calendar_2027("ebit") == pytest.approx((14_367 + 17_742) / 2)  # June year-end: half of each fiscal year
    assert lam.multiples()["P/E"] == pytest.approx(191.13 / ((9.567 + 12.33) / 2))
    table = peer_table()
    assert table.loc["Peer median", "P/E"] == pytest.approx(np.median([peer.multiples()["P/E"] for peer in PEERS]))


def test_peer_implied_values_return_the_share_price_at_asml_own_multiple() -> None:
    implied = peer_implied_values(peers=(ASML_CONSENSUS,))
    assert np.allclose(implied, ASML_CONSENSUS.price)
    implied = peer_implied_values()
    assert np.all(implied["Low"] < implied["Median"]) and np.all(implied["Median"] < implied["High"])


def test_analyst_targets_are_converted_and_discounted() -> None:
    targets = analyst_targets_today(cost_of_equity=0.087)
    assert targets["Median"] == pytest.approx(ANALYST_TARGETS_USD["Median"] / ASML_MARKET.eur_usd / 1.087)


def test_export_controls() -> None:
    center = central_values()
    base = central_value()
    assert float(export_control_scenarios(center, 0.0)) == pytest.approx(base)
    adjusting, fixed = (float(export_control_scenarios(center, 0.10, flag)) for flag in (True, False))
    assert fixed < adjusting < base  # costs that do not shrink make the loss worse
    results = simulate_asml(20_000, seed=1, revenue_margin_correlation=0.5)
    table = export_control_table(results).set_index("Case")
    assert table["P(value < price)"].is_monotonic_increasing


def test_october_forecast_review_keeps_october_assumptions() -> None:
    review = forecast_review(100_000, 42, 0.5)
    assert review["Share price, 15 October 2026"] == 1_464.20
    assert review["October model rolled forward: P50"] == pytest.approx(1_408, abs=8)


def test_football_field_layout() -> None:
    dcf = np.arange(1, 101, dtype=float)
    table = football_field(dcf, dcf * 2, dcf / 2, cost_of_equity=0.087)
    assert list(table.columns) == ["Low", "Central", "High", "Share price"]
    assert table.iloc[0]["Central"] == pytest.approx(np.percentile(dcf, 50))
    assert np.all(table["Low"] <= table["Central"]) and np.all(table["Central"] <= table["High"])
