"""Relative valuation of ASML: calendarised forward multiples of six peers and analyst price targets.

Every multiple is rebuilt here from three published figures rather than copied from a website, so that all companies
share the same price date (21 December 2026 close) and the same forecast period (calendar 2027).

Sources:
- consensus EBITDA, EBIT, EPS, market capitalisation and enterprise value: MarketScreener valuation pages, read
  between 11 November (Tokyo Electron) and 20 December 2026 (the exact page date is stored with each peer). KLA's
  EPS is its consensus net income divided by 1.303bn shares;
- closing prices on 21 December 2026: Euronext, Nasdaq and Tokyo Stock Exchange;
- analyst price targets: stockanalysis.com (S&P Global, 41 analysts), page read on 12 December 2026, i.e. before
  Congress passed the MATCH Act.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from mc_valuation.asml.assumptions import ASML_MARKET, MarketData

MULTIPLES = ("EV / EBITDA", "EV / EBIT", "P/E")


@dataclass(frozen=True)
class Company:
    """A listed company: price data and consensus for the two fiscal years that cover calendar 2027.

    Amounts are in millions of the reporting currency. `first_year` ends during calendar 2027 and `second_year` is the
    next one. For a December year-end, the first year is calendar 2027 itself.
    """

    name: str
    currency: str
    fiscal_year_end_month: int
    price: float  # close on 21 December 2026
    reference_price: float  # price used by the source for its market capitalisation
    reference_market_cap: float
    reference_enterprise_value: float
    ebitda: tuple[float, float]
    ebit: tuple[float, float]
    eps: tuple[float, float]
    page_date: str

    @property
    def first_year_weight(self) -> float:
        """Share of calendar 2027 covered by the fiscal year ending in 2027 (June year-end: 6/12)."""
        return self.fiscal_year_end_month / 12

    @property
    def market_cap(self) -> float:
        """Market capitalisation at the 21 December price (same number of shares as the source)."""
        return self.reference_market_cap * self.price / self.reference_price

    @property
    def net_debt(self) -> float:
        """Net debt used by the source (negative = net cash)."""
        return self.reference_enterprise_value - self.reference_market_cap

    @property
    def enterprise_value(self) -> float:
        return self.market_cap + self.net_debt

    @property
    def shares(self) -> float:
        """Number of shares, in millions."""
        return self.reference_market_cap / self.reference_price

    def calendar_2027(self, metric: str) -> float:
        """Consensus for calendar 2027: fiscal years weighted by the months they have in 2027."""
        first, second = getattr(self, metric)
        return self.first_year_weight * first + (1 - self.first_year_weight) * second

    def multiples(self) -> dict[str, float]:
        return {"EV / EBITDA": self.enterprise_value / self.calendar_2027("ebitda"),
                "EV / EBIT": self.enterprise_value / self.calendar_2027("ebit"),
                "P/E": self.price / self.calendar_2027("eps")}


PEERS = (
    Company("Applied Materials", "USD", 10, 317.75, 328.26, 258_382, 253_692, (18_119, 22_547), (17_382, 21_729),
            (19.11, 24.40), "18 December 2026"),
    Company("Lam Research", "USD", 6, 191.13, 196.50, 245_462, 239_140, (14_750, 18_193), (14_367, 17_742),
            (9.567, 12.33), "4 December 2026"),
    Company("KLA", "USD", 6, 147.04, 147.04, 191_590, 194_590, (9_231, 11_151), (8_846, 10_661),
            (5.626, 6.851), "20 December 2026"),
    Company("Tokyo Electron", "JPY", 3, 8_545.0, 9_006.0, 20_385_520, 20_123_546, (1_217_986, 1_674_135),
            (1_089_857, 1_519_267), (374.1, 514.2), "11 November 2026"),
    Company("ASM International", "EUR", 12, 642.00, 651.20, 31_779, 30_378, (2_354, 2_806), (2_074, 2_500),
            (35.22, 42.88), "18 December 2026"),
    Company("BE Semiconductor (Besi)", "EUR", 12, 142.35, 137.20, 11_089, 10_853, (662.7, 832.3), (615.2, 784.1),
            (6.396, 8.041), "14 December 2026"),
)
ASML_CONSENSUS = Company("ASML", "EUR", 12, 1_295.40, 1_322.60, 503_781, 489_316, (26_937, 34_733), (25_429, 32_964),
                         (57.55, 76.00), "18 December 2026")
ASML_REVENUE_CONSENSUS = {2026: 44_458e6, 2027: 57_632e6, 2028: 70_803e6}  # €, MarketScreener, 18 December 2026

# Twelve-month analyst price targets for the US listing (one ADR = one share), in $.
ANALYST_TARGETS_USD = {"Low": 834.14, "Median": 2_139.0, "High": 2_855.0}


def peer_table(peers: tuple[Company, ...] = PEERS, asml: Company = ASML_CONSENSUS) -> pd.DataFrame:
    """Calendar-2027 multiples of each peer, their median, and ASML's own multiples."""
    table = pd.DataFrame({peer.name: peer.multiples() for peer in peers}).T[list(MULTIPLES)]
    table.loc["Peer median"] = table.median()
    table.loc[asml.name] = asml.multiples()
    table.loc["ASML premium to the median"] = table.loc[asml.name] / table.loc["Peer median"] - 1
    return table


def peer_implied_values(peers: tuple[Company, ...] = PEERS, asml: Company = ASML_CONSENSUS) -> pd.DataFrame:
    """ASML's value per share at the lowest, median and highest peer multiple, for each multiple.

    EV multiples: multiple × ASML's 2027 metric, minus net debt, divided by the number of shares. P/E: multiple × EPS.
    """
    rows = {}
    for multiple, metric in zip(MULTIPLES, ("ebitda", "ebit", "eps")):
        values = np.array([peer.multiples()[multiple] for peer in peers])
        chosen = np.array([values.min(), np.median(values), values.max()]) * asml.calendar_2027(metric)
        rows[multiple] = chosen if metric == "eps" else (chosen - asml.net_debt) / asml.shares
    return pd.DataFrame(rows, index=["Low", "Median", "High"]).T


def analyst_targets_today(cost_of_equity: float, market: MarketData = ASML_MARKET) -> pd.Series:
    """Analyst targets in €, discounted back one year: a target is a price expected in twelve months."""
    return pd.Series({key: value / market.eur_usd / (1 + cost_of_equity)
                      for key, value in ANALYST_TARGETS_USD.items()})


def football_field(dcf_values: np.ndarray, exit_multiple_values: np.ndarray, stressed_values: np.ndarray,
                   cost_of_equity: float, market: MarketData = ASML_MARKET) -> pd.DataFrame:
    """Low / central / high value per share for each method, side by side with the share price.

    For the Monte Carlo DCFs: P5 / P50 / P95. For peer multiples: lowest / median / highest peer. For analyst
    targets: low / median / high target, in € and discounted back one year.
    """
    peers = peer_implied_values()
    rows = {
        "DCF, perpetuity terminal value": np.percentile(dcf_values, [5, 50, 95]),
        "DCF, exit-multiple terminal value": np.percentile(exit_multiple_values, [5, 50, 95]),
        "DCF with China export controls": np.percentile(stressed_values, [5, 50, 95]),
        "Peers, EV / EBITDA 2027": peers.loc["EV / EBITDA"].to_numpy(),
        "Peers, EV / EBIT 2027": peers.loc["EV / EBIT"].to_numpy(),
        "Peers, P/E 2027": peers.loc["P/E"].to_numpy(),
        "Analyst targets, discounted 1 year": analyst_targets_today(cost_of_equity, market).to_numpy(),
    }
    table = pd.DataFrame(rows, index=["Low", "Central", "High"]).T
    table["Share price"] = market.share_price
    return table
