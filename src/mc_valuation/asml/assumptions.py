"""ASML valuation assumptions, with their sources.

Main sources:
- ASML Annual Report 2025 (US GAAP): consolidated statements of operations, balance sheet and cash flows
  (pages 276–281), net system sales per technology (note 2), Eurobonds and leases (notes 14 and 16),
  2026 outlook and 2030 revenue opportunity (CFO letter, page 52);
- ASML Q2 2026 results (15 July 2026): 2026 dividends, EUV capacity plans for 2027;
- ASML Q3 2026 results (14 October 2026): nine-month 2026 accounts, Q4 and full-year 2026 guidance, supply
  short of demand in 2027 and 2028;
- Market data at the 21 December 2026 close: Euronext share price, 10-year Bund yield, ECB EUR/USD reference rate;
- A. Damodaran, implied equity risk premium (January 2026 update);
- SEMI equipment market forecasts: wafer fab equipment (WFE) sales 2024–2028;
- Analyst consensus (S&P Global via stockanalysis.com and Yahoo Finance, checked 16 October 2026).

The operating assumptions are frozen at 16 October 2026. Since then, only observable market data (price, date,
dividends, Bund, EUR/USD) and two method corrections (beta, discounting of the exit multiple) have changed.
"""

from dataclasses import dataclass, replace

from mc_valuation.distributions import NormalParams, PertMixture, PertParams

TERMINAL_METHODS = {
    "value_driver": "Value-driver formula (growth and RONIC)",
    "exit_multiple": "Exit multiple (EV / next-year NOPAT)",
    "gordon_fcf": "Gordon growth on the last FCF (first version of the model)",
}


@dataclass(frozen=True)
class MarketData:
    """Balance sheet at 31 December 2025 and market data, to bridge from Enterprise Value to value per share."""

    share_price: float = 1_295.40  # € per share, Euronext close on 21 December 2026
    shares_outstanding: float = 385_417_665  # issued and outstanding at 31 December 2025 (balance sheet)
    cash: float = 13_321.9e6  # cash and cash equivalents €12,916.0m + short-term investments €405.9m
    debt: float = 4_390.9e6  # short-term borrowings and current LT debt €1,681.9m + long-term debt €2,709.0m
    lease_liabilities: float = 251.4e6  # note 14
    non_operating_assets: float = 2_143.3e6  # equity method investments €822.6m (Zeiss) + equity investments €1,320.7m
    years_since_balance_sheet: float = 355 / 365  # 31 December 2025 → 21 December 2026
    # € per share: €1.60 (Feb) + €2.70 final 2025 (May) + €1.88 (Aug) + €1.88 (4 November 2026) interims.
    dividends_paid_since: float = 8.06
    eur_usd: float = 1.07  # $ per €: ECB reference rate 1.0707 on 21 December 2026

    @property
    def net_cash(self) -> float:
        """Net cash (positive) at 31 December 2025, leases included as debt."""
        return self.cash - self.debt - self.lease_liabilities


@dataclass(frozen=True)
class OperatingAssumptions:
    """Operating assumptions treated as certain (not simulated).

    Three stages: 2026–2030 explicit forecast; from 2031, a high-growth period whose length is simulated
    (growth fades to the perpetual rate by a year between 2036 and 2050), then perpetual growth; terminal
    value at the end of the explicit horizon (2050).
    """

    horizon_years: int = 25  # explicit cash flows 2026–2050, long enough for the longest high-growth period
    years_to_target: int = 5  # 2030 is the 5th forecast year
    revenue_last_year: float = 32_667.3e6  # total net sales 2025
    # 2026 guidance €44–45bn (Q3 2026 results), midpoint: €29.76bn in the first nine months + Q4 guided at
    # €14.2–15.2bn.
    revenue_first_year: float = 44.5e9
    # 2027 = analyst consensus after the Q3 results (€57.2bn, 38 analysts). Visibility is high: ASML expects its
    # planned 2027 and 2028 supply to fall short of demand (Q3 2026 results). None = constant growth from 2026.
    revenue_second_year: float | None = 57.2e9
    gross_margin_first_year: float = 0.56  # 2026 guidance "around 56%" (Q3 2026 results): 55.0% over 9 months, ~57% in Q4
    # R&D + SG&A in 2026: €4.59bn over 9 months + about €1.6bn guided for Q4 = €6.19bn on €44.5bn of sales.
    opex_ratio_first_year: float = 0.139
    tax_rate: float = 0.17  # 2026 annualised effective tax rate guidance (Annual Report 2025, page 52); 16.7% over 9M 2026
    depreciation_rate: float = 0.035  # D&A / sales: 3.1% in 2025 (€1,025.9m), 2.6% over 9M 2026, rising with capacity
    capex_rate: float = 0.05  # PP&E + intangibles / sales: 4.2% over 9M 2026, 5.0% in 2025, 7.4% in 2024
    # Net working capital invested per € of additional sales (assumption). Conservative for now: customer
    # prepayments (non-current contract liabilities €3.4bn → €9.3bn in 9M 2026) funded the 2026 growth.
    working_capital_rate: float = 0.10
    # ROIC 2025 ≈ 106%: NOPAT €9.3bn (EBIT €11.3bn × (1 − 17.7%)) on €8.8bn of invested capital (equity €19.6bn
    # − net cash €8.7bn − non-operating assets €2.1bn), flattered by customer prepayments. In perpetuity, new
    # capital is assumed to earn 40%: still far above the cost of capital (EUV monopoly), well below today's level.
    terminal_ronic: float = 0.40
    terminal_method: str = "value_driver"
    exit_multiple: float = 20.0  # EV / next-year NOPAT, cross-check only (mature semiconductor-equipment level)
    # Cash flows arrive throughout the year, not on 31 December: the whole DCF value is multiplied by
    # (1 + WACC)^0.5 (mid-year convention, as in McKinsey's Valuation). An exit multiple is the exception: it gives
    # the price of the company on 31 December 2050, so that terminal value is discounted over the full 25 years.
    mid_year_discounting: bool = True


@dataclass(frozen=True)
class UncertainInputs:
    """The ten simulated drivers. Revenue 2030 = WFE market 2030 × ASML revenue per $ of WFE ÷ EUR/USD."""

    wfe_2030: PertMixture
    asml_wfe_share: PertParams
    gross_margin_2030: PertParams
    opex_ratio: NormalParams
    growth_2031: PertParams
    growth_end_year: PertParams
    terminal_growth: PertParams
    risk_free: NormalParams
    beta: PertParams
    equity_premium: PertParams


ASML_MARKET = MarketData()
ASML_OPERATIONS = OperatingAssumptions()

ASML_INPUTS = UncertainInputs(
    # Wafer fab equipment (WFE) market in 2030, in $: what chipmakers spend on fab tools, the market ASML sells
    # into. SEMI: $104.3bn in 2024, $116.9bn in 2025, $143.9bn forecast for 2026, then +21.8% in 2027 and +14.1%
    # in 2028, i.e. about $200bn in 2028. Three regimes for 2028–2030. Downturn: AI capex digestion and tighter
    # export controls on China; WFE has fallen 15–25% from peak to trough in past cycles. Base: growth slows to
    # about 5% a year. AI super-cycle: about 15% a year continues.
    # Weights 15% / 55% / 30% (20% / 55% / 25% before the Q3 2026 results): ASML now expects demand to exceed its
    # planned supply in 2027 and 2028, and some customers want to place orders for 2029 and 2030. A digestion
    # remains possible after 2028, but less likely.
    wfe_2030=PertMixture(
        components=(PertParams(150e9, 175e9, 200e9), PertParams(195e9, 220e9, 245e9),
                    PertParams(240e9, 265e9, 300e9)),
        weights=(0.15, 0.55, 0.30),
        names=("Downturn", "Base", "AI super-cycle"),
    ),
    # ASML revenue (systems and installed-base services) per $ of WFE, the "lithography intensity" of chip
    # making. It rose from 29% in 2024 (€28.3bn × 1.08 / $104.3bn) to 32% in 2025 (€32.7bn × 1.13 / $116.9bn)
    # and about 36% in 2026 (€44.5bn × 1.15 / $143.9bn): more EUV layers per wafer, High-NA systems sold at about
    # twice the price of low-NA EUV, and a growing installed base. Downside: a memory-heavy or China-heavy mix
    # (China can only buy DUV) and dilution from other tool makers' growth in advanced packaging.
    asml_wfe_share=PertParams(minimum=0.33, mode=0.38, maximum=0.42),
    # Company target for 2030: 56–60% (52.8% in 2025, 54–56% guided for 2026). EUV and High-NA mix and the
    # growing installed base push the margin up; dilutive early High-NA systems cap the upside.
    gross_margin_2030=PertParams(minimum=0.54, mode=0.59, maximum=0.62),
    # R&D + SG&A / sales at scale: 18.2% in 2025, 13.9% in 2026 as sales jump 36%. Costs keep growing slower
    # than sales, but R&D for High-NA and Hyper-NA keeps the ratio from falling much further: 13% ± 1.5%.
    opex_ratio=NormalParams(mean=0.13, sd=0.015),
    # Revenue growth in 2031, fading linearly to the perpetual rate by the end of the high-growth period.
    # Semiconductor equipment is cyclical: a flat period after the AI build-out is possible.
    growth_2031=PertParams(minimum=0.0, mode=0.08, maximum=0.14),
    # Year in which growth reaches the perpetual rate: how long the EUV technology lead keeps ASML's growth
    # above the economy's. Minimum 2036: High-NA is the last generation and competitors (Chinese EUV
    # programmes, nanoimprint) or a lower lithography intensity catch up in the 2030s. Mode 2042: one more
    # generation after High-NA, Hyper-NA (numerical aperture 0.75, in research), carries the lead about a
    # dozen years past 2030. Maximum 2050: Hyper-NA plus AI-driven compute demand keep chips growing faster
    # than GDP for two decades.
    growth_end_year=PertParams(minimum=2036, mode=2042, maximum=2050),
    # Perpetual nominal growth: about inflation (2%) plus a share of real growth in chip demand.
    terminal_growth=PertParams(minimum=0.015, mode=0.025, maximum=0.035),
    # Cost of equity = Rf + β × ERP. Debt is under 1% of value, so WACC ≈ cost of equity.
    # Rf: 10-year Bund yield, 3.21% on 21 December 2026 (3.38% on 15 October).
    risk_free=NormalParams(mean=0.032, sd=0.0025),
    # β: published estimates run from 1.15 (1-year raw) to 1.43 (5-year, Blume-adjusted). Without a reason to favour
    # one window, the mode is the midpoint. (Until October 2026 the mode was 1.2, at the low end of that range.)
    beta=PertParams(minimum=1.15, mode=1.29, maximum=1.43),
    # ERP: 4.23% implied premium (Damodaran, January 2026); 5.5% at the top of the range used by practitioners.
    equity_premium=PertParams(minimum=0.0375, mode=0.0425, maximum=0.055),
)

# WFE market–gross margin correlation: ASML's own targets pair low revenue with low margin (€44bn ↔ 56%) and
# high revenue with high margin (€60bn ↔ 60%), through operating leverage and EUV mix. Also tested at 0 and +0.8.
REVENUE_MARGIN_CORRELATION = 0.5
CORRELATIONS_TO_COMPARE = (0.0, 0.5, 0.8)

# US export controls (MATCH Act), passed by Congress on 21 December 2026 and awaiting the President's signature:
# licences, normally denied, for selling immersion DUV tools to China and for servicing them. ASML expects China to
# be about 20% of 2026 sales, and analysts estimate that about half of that is exposed: 10% of sales.
# Kept as a separate stress test, outside the simulated drivers: it is an event, not a market forecast.
EXPORT_CONTROL_REVENUE_LOSS = 0.10

ASML_DEFAULT_ITERATIONS = 100_000

# Versions of the model kept for comparison: operating settings, market data, central drivers and results of
# scripts/run_asml.py at that version (1,000,000 iterations, seed 42). The first three versions used the
# 2 October 2026 share price (€1,653) and the Q2 2026 guidance.
_OCTOBER_2_MARKET = MarketData(share_price=1_653.00, years_since_balance_sheet=275 / 365, dividends_paid_since=6.18,
                               eur_usd=1.15)
_Q2_GUIDANCE = {"revenue_first_year": 44.0e9, "gross_margin_first_year": 0.55, "opex_ratio_first_year": 0.17}
# First version: 10-year horizon, Gordon growth on the 2035 FCF, perpetual growth fixed at 2.5%,
# WACC ~ Normal(9.0%, 0.75%), single PERT €55/75/100bn for 2030 revenue.
FIRST_VERSION = {
    "operations": OperatingAssumptions(horizon_years=10, terminal_method="gordon_fcf", revenue_second_year=None,
                                       mid_year_discounting=False, **_Q2_GUIDANCE),
    "market": _OCTOBER_2_MARKET,
    "central_drivers": {"revenue_2030": 75e9, "gross_margin_2030": 0.59, "opex_ratio": 0.15, "growth_2031": 0.08,
                        "growth_end_year": 2035, "terminal_growth": 0.025, "wacc": 0.09},
    "results": {"Value, central scenario": 1_068.0, "Mean value per share": 1_083.0, "P5": 795.0, "P50": 1_062.0,
                "P95": 1_440.0, "P(value < price)": 0.991},
}
# Second version (7 October 2026): fade fixed to 2040, value-driver terminal value, WACC from its components,
# three regimes for 2030 revenue (€45/55/65bn, €60/75/90bn, €85/100/125bn), end-of-year discounting.
SECOND_VERSION = {
    "operations": OperatingAssumptions(horizon_years=15, revenue_second_year=None, mid_year_discounting=False,
                                       **_Q2_GUIDANCE),
    "market": _OCTOBER_2_MARKET,
    "central_drivers": {"revenue_2030": 75e9, "gross_margin_2030": 0.59, "opex_ratio": 0.15, "growth_2031": 0.08,
                        "growth_end_year": 2040, "terminal_growth": 0.025, "wacc": 0.087},
    "results": {"Value, central scenario": 1_210.0, "Mean value per share": 1_210.0, "P5": 766.0, "P50": 1_168.0,
                "P95": 1_796.0, "P(value < price)": 0.905},
}
# Third version (13 October 2026): revenue from the WFE market, simulated end of the high-growth period,
# 2027 consensus at €54.7bn, mid-year discounting, WFE regime weights 20% / 55% / 25%.
THIRD_VERSION = {
    "operations": OperatingAssumptions(revenue_second_year=54.7e9, **_Q2_GUIDANCE),
    "market": _OCTOBER_2_MARKET,
    "central_drivers": {"wfe_2030": 220e9, "asml_wfe_share": 0.38, "gross_margin_2030": 0.59, "opex_ratio": 0.15,
                        "growth_2031": 0.08, "growth_end_year": 2042, "terminal_growth": 0.025, "wacc": 0.087},
    "results": {"Value, central scenario": 1_274.0, "Mean value per share": 1_247.0, "P5": 848.0, "P50": 1_216.0,
                "P95": 1_752.0, "P(value < price)": 0.916},
}
# Fourth version (16 October 2026): Q3 2026 results and 15 October market data. This is the forecast reviewed two
# months later in docs/ASML_REPORT.md, so its inputs are kept exactly as published.
OCTOBER_MARKET = MarketData(share_price=1_464.20, years_since_balance_sheet=288 / 365, dividends_paid_since=6.18,
                            eur_usd=1.12)
OCTOBER_INPUTS = replace(ASML_INPUTS, risk_free=NormalParams(mean=0.034, sd=0.0025),
                         beta=PertParams(minimum=1.0, mode=1.2, maximum=1.45))
FOURTH_VERSION = {
    "operations": ASML_OPERATIONS,
    "market": OCTOBER_MARKET,
    "central_drivers": {"wfe_2030": 220e9, "asml_wfe_share": 0.38, "gross_margin_2030": 0.59, "opex_ratio": 0.13,
                        "growth_2031": 0.08, "growth_end_year": 2042, "terminal_growth": 0.025, "wacc": 0.085},
    "results": {"Value, central scenario": 1_428.0, "Mean value per share": 1_424.0, "P5": 970.0, "P50": 1_388.0,
                "P95": 1_996.0, "P(value < price)": 0.595},
}
