"""Vectorised three-stage ASML DCF: each driver is an array of n scenarios, each flow an (n, years) matrix.

Convention: Year 0 = 31 December 2025 (latest annual balance sheet), Year 1 = 2026 … Year 25 = 2050,
flows discounted at mid-year. Stage 1 (2026–2030): explicit forecast up to the 2030 drivers. Stage 2
(from 2031): growth fades to the perpetual rate by a simulated end year, then stays there. Stage 3:
terminal value at the end of 2050. The value per share is then rolled forward to the share-price date.
"""

import numpy as np
from numpy.typing import ArrayLike

from mc_valuation.asml.assumptions import ASML_MARKET, ASML_OPERATIONS, MarketData, OperatingAssumptions


def _column(values: ArrayLike) -> np.ndarray:
    """(n,) → (n, 1) so that one scenario per row broadcasts against one year per column."""
    return np.asarray(values, dtype=float)[..., np.newaxis]


def cost_of_capital(risk_free: ArrayLike, beta: ArrayLike, equity_premium: ArrayLike) -> np.ndarray:
    """CAPM: Rf + β × ERP. ASML's debt is under 1% of its value, so the WACC equals the cost of equity."""
    return np.asarray(risk_free, dtype=float) + np.asarray(beta, dtype=float) * np.asarray(equity_premium, dtype=float)


def revenue_2030_from_market(wfe_2030: ArrayLike, asml_wfe_share: ArrayLike, eur_usd: float) -> np.ndarray:
    """Revenue 2030 in € = WFE market in $ × ASML revenue per $ of WFE ÷ EUR/USD ($ per €)."""
    return np.asarray(wfe_2030, dtype=float) * np.asarray(asml_wfe_share, dtype=float) / eur_usd


def fade_weights(growth_end_year: ArrayLike, operations: OperatingAssumptions = ASML_OPERATIONS) -> np.ndarray:
    """Share of the 2031 extra growth still present each year from 2031: 1 in 2031, then down to 0.

    With an end year of 2040 (a 10-year fade): 1, 0.9, …, 0.1 over 2031–2040, then 0 from 2041. The end year
    can be fractional: one draw of 2042.6 gives a fade of 12.6 years.
    """
    fade_length = _column(growth_end_year) - (2025 + operations.years_to_target)  # years after 2030
    if np.any(fade_length <= 0):
        raise ValueError("The high-growth period must end after 2030.")
    years_after_target = np.arange(1, operations.horizon_years - operations.years_to_target + 1)  # 1 = 2031
    return np.clip(1 - (years_after_target - 1) / fade_length, 0.0, 1.0)


def revenue_path(revenue_2030: ArrayLike, growth_2031: ArrayLike, terminal_growth: ArrayLike,
                 growth_end_year: ArrayLike, operations: OperatingAssumptions = ASML_OPERATIONS) -> np.ndarray:
    """Revenue over the explicit horizon.

    2026 = guidance; 2027 = analyst consensus (if set); then constant growth up to the 2030 driver. From 2031,
    growth starts at the 2031 driver and fades linearly to the perpetual rate by the end year.
    """
    terminal, growth_start, end_year = _column(terminal_growth), _column(growth_2031), _column(growth_end_year)
    target = _column(revenue_2030)
    target = np.broadcast_to(target, np.broadcast_shapes(target.shape, terminal.shape, growth_start.shape,
                                                         end_year.shape))  # one row per scenario
    if operations.revenue_second_year is None:
        start, first_years = operations.revenue_first_year, np.empty(target.shape[:-1] + (0,))
    else:  # 2026 guidance, then constant growth from the 2027 consensus
        start = operations.revenue_second_year
        first_years = np.broadcast_to(operations.revenue_first_year, target.shape)
    steps = operations.years_to_target - first_years.shape[-1]
    step = np.arange(steps) / (steps - 1)  # 0, ⅓, ⅔, 1 from 2027 (0, ¼, ½, ¾, 1 from 2026)
    early = np.concatenate([first_years, start * (target / start) ** step], axis=-1)

    growth = terminal + (growth_start - terminal) * fade_weights(growth_end_year, operations)
    late = target * np.cumprod(1 + growth, axis=-1)
    return np.concatenate([early, late], axis=-1)


def ramp(start: float, end: ArrayLike, operations: OperatingAssumptions = ASML_OPERATIONS) -> np.ndarray:
    """Moves linearly from the 2026 value to the 2030 value, then stays flat."""
    years = np.arange(operations.horizon_years)
    progress = np.minimum(years / (operations.years_to_target - 1), 1.0)
    return start + (_column(end) - start) * progress


def free_cash_flows(
    revenue_2030: ArrayLike,
    gross_margin_2030: ArrayLike,
    opex_ratio: ArrayLike,
    growth_2031: ArrayLike,
    terminal_growth: ArrayLike,
    growth_end_year: ArrayLike,
    operations: OperatingAssumptions = ASML_OPERATIONS,
) -> dict[str, np.ndarray]:
    """Projects flows over the explicit horizon: shape (n, years) for n scenarios, (years,) for a single one."""
    revenue = revenue_path(revenue_2030, growth_2031, terminal_growth, growth_end_year, operations)
    gross_margin = ramp(operations.gross_margin_first_year, gross_margin_2030, operations)
    opex = ramp(operations.opex_ratio_first_year, opex_ratio, operations)

    ebit = revenue * (gross_margin - opex)  # income from operations (R&D and SG&A already include D&A)
    taxes = operations.tax_rate * np.maximum(ebit, 0)
    depreciation = operations.depreciation_rate * revenue
    capex = operations.capex_rate * revenue
    previous_revenue = np.concatenate(
        [np.broadcast_to(operations.revenue_last_year, revenue[..., :1].shape), revenue[..., :-1]], axis=-1)
    working_capital = operations.working_capital_rate * (revenue - previous_revenue)
    nopat = ebit - taxes
    fcf = nopat + depreciation - capex - working_capital
    return {"revenue": revenue, "gross_margin": gross_margin, "ebit": ebit, "taxes": taxes, "nopat": nopat,
            "capex": capex, "working_capital": working_capital, "fcf": fcf}


def terminal_multiple(wacc: ArrayLike, terminal_growth: ArrayLike,
                      operations: OperatingAssumptions = ASML_OPERATIONS) -> np.ndarray:
    """Terminal value / next-year NOPAT implied by the value-driver formula: (1 − g / RONIC) / (WACC − g).

    Growing at g requires reinvesting g / RONIC of NOPAT each year; the rest is free cash flow.
    """
    wacc = np.asarray(wacc, dtype=float)
    growth = np.asarray(terminal_growth, dtype=float)
    if np.any(wacc <= growth):
        raise ValueError("The WACC must be greater than the perpetual growth rate.")
    return (1 - growth / operations.terminal_ronic) / (wacc - growth)


def terminal_value(flows: dict[str, np.ndarray], wacc: ArrayLike, terminal_growth: ArrayLike,
                   operations: OperatingAssumptions = ASML_OPERATIONS) -> np.ndarray:
    """Value at the end of the explicit horizon of all later cash flows, by the selected method."""
    wacc = np.asarray(wacc, dtype=float)
    growth = np.asarray(terminal_growth, dtype=float)
    next_nopat = flows["nopat"][..., -1] * (1 + growth)
    if operations.terminal_method == "value_driver":
        return next_nopat * terminal_multiple(wacc, growth, operations)
    if operations.terminal_method == "exit_multiple":
        return next_nopat * operations.exit_multiple
    if operations.terminal_method == "gordon_fcf":
        if np.any(wacc <= growth):
            raise ValueError("The WACC must be greater than the perpetual growth rate.")
        return flows["fcf"][..., -1] * (1 + growth) / (wacc - growth)
    raise ValueError(f"Unknown terminal-value method: {operations.terminal_method}")


def enterprise_value(fcf: np.ndarray, terminal: ArrayLike, wacc: ArrayLike, mid_year: bool = False,
                     mid_year_terminal: bool | None = None) -> np.ndarray:
    """Present value of the explicit FCFs + present value of the terminal value.

    With `mid_year`, every flow is assumed to arrive half a year earlier, so its present value is multiplied by
    (1 + WACC)^0.5. The terminal value follows the same rule unless `mid_year_terminal` says otherwise.
    """
    wacc = _column(wacc)
    if mid_year_terminal is None:
        mid_year_terminal = mid_year
    years = np.arange(1, fcf.shape[-1] + 1)
    discount_factors = 1 / (1 + wacc) ** years
    half_year = (1 + wacc[..., 0]) ** 0.5
    explicit = (fcf * discount_factors).sum(axis=-1) * (half_year if mid_year else 1.0)
    final = np.asarray(terminal, dtype=float) * discount_factors[..., -1] * (half_year if mid_year_terminal else 1.0)
    return explicit + final


def value_per_share(
    revenue_2030: ArrayLike,
    gross_margin_2030: ArrayLike,
    opex_ratio: ArrayLike,
    growth_2031: ArrayLike,
    terminal_growth: ArrayLike,
    growth_end_year: ArrayLike,
    wacc: ArrayLike,
    operations: OperatingAssumptions = ASML_OPERATIONS,
    market: MarketData = ASML_MARKET,
) -> np.ndarray:
    """Intrinsic value per share at the share-price date.

    Equity value at 31 December 2025 = Enterprise Value + net cash + non-operating assets. Per share, it is
    rolled forward to the share-price date at the cost of capital, minus the dividends paid in between.
    """
    flows = free_cash_flows(revenue_2030, gross_margin_2030, opex_ratio, growth_2031, terminal_growth,
                            growth_end_year, operations)
    terminal = terminal_value(flows, wacc, terminal_growth, operations)
    # A perpetuity formula values flows that also arrive mid-year. An exit multiple is a price paid on 31 December.
    mid_year_terminal = operations.mid_year_discounting and operations.terminal_method != "exit_multiple"
    equity_value = (enterprise_value(flows["fcf"], terminal, wacc, operations.mid_year_discounting, mid_year_terminal)
                    + market.net_cash + market.non_operating_assets)
    per_share_at_year_end = equity_value / market.shares_outstanding
    rolled_forward = (per_share_at_year_end * (1 + np.asarray(wacc, dtype=float)) ** market.years_since_balance_sheet
                      - market.dividends_paid_since)
    return np.maximum(rolled_forward, 0)
