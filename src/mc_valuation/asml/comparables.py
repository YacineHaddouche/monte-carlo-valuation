"""Relative valuation of ASML: peer multiples and analyst price targets, to cross-check the DCF.

Sources (checked 16 October 2026, prices at the 15 October close): stockanalysis.com statistics pages
(forward P/E on next fiscal year's consensus EPS) and analyst forecast page (S&P Global consensus, 41
analysts); Yahoo Finance for ASML's 2026 and 2027 consensus EPS. Lam Research and KLA close their fiscal
year in June, Applied Materials in October, so their "next fiscal year" covers roughly the same twelve months
as ASML's calendar 2027.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from mc_valuation.asml.assumptions import ASML_MARKET, MarketData


@dataclass(frozen=True)
class Peer:
    """A listed semiconductor-equipment company and its multiples."""

    name: str
    forward_pe: float  # share price / next fiscal year's consensus EPS
    trailing_pe: float  # share price / last twelve months' EPS
    ev_ebit: float  # Enterprise Value / last twelve months' EBIT


PEERS = (
    Peer("Applied Materials", forward_pe=24.41, trailing_pe=37.09, ev_ebit=35.25),
    Peer("Lam Research", forward_pe=29.28, trailing_pe=48.17, ev_ebit=42.17),
    Peer("KLA", forward_pe=32.08, trailing_pe=47.67, ev_ebit=40.44),
)
ASML_MULTIPLES = Peer("ASML", forward_pe=25.74, trailing_pe=41.03, ev_ebit=35.63)

ASML_EPS_2027_CONSENSUS = 55.54  # €, average of 27 analysts' 2027 EPS estimates after the Q3 2026 results
ASML_EPS_2026_CONSENSUS = 40.82  # €, average of 25 analysts' 2026 EPS estimates after the Q3 2026 results
# Twelve-month analyst price targets for the US listing (one ADR = one share), in $.
ANALYST_TARGETS_USD = {"Low": 869.15, "Median": 2_308.0, "High": 2_888.0}


def peer_table(peers: tuple[Peer, ...] = PEERS, asml: Peer = ASML_MULTIPLES) -> pd.DataFrame:
    """Multiples of each peer, their median, and ASML's own multiples."""
    table = pd.DataFrame([vars(peer) for peer in peers]).set_index("name")
    table.loc["Peer median"] = table.median()
    table.loc[asml.name] = [asml.forward_pe, asml.trailing_pe, asml.ev_ebit]
    table.columns = ["Forward P/E", "Trailing P/E", "EV / EBIT"]
    table.index.name = None
    return table


def peer_implied_values(eps: float = ASML_EPS_2027_CONSENSUS, peers: tuple[Peer, ...] = PEERS) -> pd.Series:
    """Value per share = peer forward P/E × ASML next-year consensus EPS: lowest, median and highest peer."""
    multiples = np.array([peer.forward_pe for peer in peers])
    return pd.Series({"Low": multiples.min() * eps, "Median": float(np.median(multiples)) * eps,
                      "High": multiples.max() * eps})


def analyst_targets_today(cost_of_equity: float, market: MarketData = ASML_MARKET) -> pd.Series:
    """Analyst targets in €, discounted back one year: a target is a price expected in twelve months."""
    return pd.Series({key: value / market.eur_usd / (1 + cost_of_equity)
                      for key, value in ANALYST_TARGETS_USD.items()})


def football_field(dcf_values: np.ndarray, exit_multiple_values: np.ndarray, cost_of_equity: float,
                   market: MarketData = ASML_MARKET) -> pd.DataFrame:
    """Low / central / high value per share for each method, side by side with the share price.

    For the two Monte Carlo DCFs: P5 / P50 / P95. For peer multiples: lowest / median / highest peer forward
    P/E. For analyst targets: low / median / high target, in € and discounted back one year.
    """
    rows = {
        "DCF Monte Carlo, value-driver terminal value": np.percentile(dcf_values, [5, 50, 95]),
        "DCF Monte Carlo, exit multiple terminal value": np.percentile(exit_multiple_values, [5, 50, 95]),
        "Peer forward P/E × 2027 consensus EPS": peer_implied_values().to_numpy(),
        "Analyst price targets (discounted 1 year)": analyst_targets_today(cost_of_equity, market).to_numpy(),
    }
    table = pd.DataFrame(rows, index=["Low", "Central", "High"]).T
    table["Share price"] = market.share_price
    return table
