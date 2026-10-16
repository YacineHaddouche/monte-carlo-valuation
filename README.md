# Monte Carlo Simulation for Valuation

[![Live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://monte-carlo-valuation.streamlit.app)

A Monte Carlo valuation toolkit built in Excel and Python. It values an investment project and a listed
company, **ASML**, by simulating all value drivers at once and reporting a full distribution of outcomes
with the probabilities attached, rather than a single point estimate.

**Live dashboard:** [monte-carlo-valuation.streamlit.app](https://monte-carlo-valuation.streamlit.app):
edit every assumption and rerun the simulation in the browser.

## Key findings

| | Investment project (NPV) | ASML (value per share) |
| --- | --- | --- |
| Deterministic / central value | €33,973 | €1,428 |
| Monte Carlo mean (1,000,000 iterations) | −€15,688 | €1,424 |
| P5 / P95 | −€208,948 / €184,174 | €970 / €1,996 |
| Probability of the adverse outcome | **P(NPV < 0) = 55.8%** | **P(value < share price of €1,464) = 59.5%** |

- **Investment project.** The base case shows a positive NPV, but once the inputs follow justified
  distributions (downside-skewed price, capacity cap, correlated demand) the mean NPV turns negative: in
  expectation the project does not cover its cost of capital.
- **ASML.** In a three-stage DCF built from sourced assumptions (Q3 2026 results, SEMI market forecasts,
  analyst consensus, technology roadmap), the share price sits near the centre of the distribution. ASML
  trades at 25.7x its 2027 consensus EPS, below its peers (median 29.3x). A reverse DCF shows the price
  needs only slightly more than the central case: €77bn of revenue in 2030 (central €74.6bn) or a WACC of
  8.36% (central 8.50%).
- **Validation.** The Python implementation matches the Excel model within sampling error on every
  statistic tested (all z-scores below 2).

> A sensitivity analysis changes one or two variables at a time. **Monte Carlo changes all variables at
> once**, each drawn from a probability distribution, and shows how likely each outcome is.

## 1. Investment project

A 5-year project: an initial investment of €800,000 in Year 0 and operations from Year 1 to Year 5.
There are no taxes, no NWC (Net Working Capital) and no salvage value.

- Annual FCF = Volume × (Price − Variable cost) − Fixed costs
- NPV = FCF × Σ 1 / (1 + r)^t − Initial investment, with r = 10%
- **Base-case NPV = €33,973.09** (Price €50, Volume 15,000, Variable cost €30, Fixed costs €80,000)
- One draw applies to all 5 years: the model captures uncertainty about the *level* of each input, not
  year-to-year noise.

| Input | Distribution | Parameters | Rationale |
| --- | --- | --- | --- |
| Price | PERT | min 44, mode 50, max 52 (α = 4, β = 2) | Three-point expert estimate, downside-skewed risk |
| Demand | Normal | mean 15,000, SD 1,500 | Market study |
| Units sold | — | `min(demand, capacity)`, capacity 17,000 | Sales are capped by production capacity |
| Variable cost | Normal | fitted on 8 historical data points (mean 30.06, sample SD 1.24) | Data shows no clear trend |
| Fixed costs | Constant | €80,000 | Contractual amount |

The Price–Demand correlation (ρ = −0.5) is modelled with a **Gaussian copula**. Standard normals are
correlated through a Cholesky decomposition, mapped to probabilities with U = Φ(X), and passed through
each inverse distribution (PERT⁻¹, Normal⁻¹).

![NPV distribution](results/npv_histograms.png)

**Results (Python, 1,000,000 iterations, seed 42)**

| | Independent normals | Justified distributions (PERT, cap, data) | Correlated, ρ = −0.5 |
| --- | --- | --- | --- |
| Mean NPV | €34,037 | −€11,940 | −€15,688 |
| Standard deviation | €201,771 | €147,580 | €119,283 |
| P5 / P50 / P95 | −284,061 / 26,151 / 378,352 € | −254,772 / −12,206 / 231,726 € | −208,948 / −17,569 / 184,174 € |
| P(NPV < 0) | 44.8% | 53.2% | 55.8% |
| SE of probability | 0.05 pt | 0.05 pt | 0.05 pt |

The negative Price–Demand correlation narrows the spread (a natural hedge) but lowers the mean, since
E[P × V] = E[P]E[V] + Cov(P, V).

**Validation against Excel.** For every model, the gap between Python and Excel on the mean NPV and on
P(NPV < 0) stays below 2 combined standard errors (at most 1.5). Details are in
[docs/VALIDATION.md](docs/VALIDATION.md); the Excel model is described in [excel/README.md](excel/README.md).

## 2. Case study: valuing ASML

ASML is the sole supplier of EUV lithography systems. In 2025 it reported €32.7bn of sales and a 52.8%
gross margin, and in July 2026 it raised its 2026 guidance to €43–45bn. The same Monte Carlo engine
drives a three-stage DCF built from the 2025 annual report (US GAAP): an explicit forecast for 2026–2030
(2026 from the Q3 2026 results and guidance, 2027 at the analyst consensus), a high-growth period of simulated length, and a
terminal value in 2050 by the value-driver formula, NOPAT × (1 − g / RONIC) / (WACC − g). Cash flows are
discounted at mid-year. Ten drivers are uncertain:

- the wafer fab equipment (WFE) market in 2030, as a weighted mixture of three regimes (downturn 15%, base
  55%, AI super-cycle 30%) anchored on SEMI's forecasts;
- ASML's revenue per $ of WFE, the lithography intensity of chip making (29% in 2024, 36% in 2026);
  revenue 2030 = WFE × share ÷ EUR/USD;
- gross margin in 2030, and R&D and SG&A as a share of sales;
- revenue growth in 2031, and the year in which the technology lead stops driving above-average growth
  (2036 / 2042 / 2050: High-NA, then Hyper-NA);
- perpetual growth;
- the risk-free rate, β and the equity risk premium, which build the WACC (Rf + β × ERP).

The WFE market and the gross margin are linked through a Gaussian copula. Net cash and non-operating
assets come from the 31 December 2025 balance sheet; the value per share is rolled forward to the
share-price date (close of 15 October 2026, €1,464.20), net of dividends paid. The DCF is then cross-checked
against peer multiples (Applied Materials, Lam Research, KLA) and analyst price targets.

| Result (1,000,000 iterations) | Value |
| --- | --- |
| Value per share, central scenario | €1,428 |
| P5 / P50 / P95 | €970 / €1,388 / €1,996 |
| **P(intrinsic value < share price)** | **59.5%** (45.3% with a 20x exit multiple as terminal value) |
| P(value < price) in the AI super-cycle regime | 30.4% |
| Peer forward P/E × 2027 consensus EPS (lowest / median / highest peer) | €1,356 / €1,626 / €1,782 |
| What the price implies (reverse DCF, one driver at a time) | €77bn of revenue in 2030, high growth until 2043, or an 8.36% WACC |

![ASML valuation](results/asml_valuation.png)

![Football field](results/asml_football_field.png)

The size of the 2030 market dominates the tornado chart, followed by growth after 2030 and the
components of the cost of capital. A first version of the model (10-year DCF, Gordon growth on the 2035
FCF) gave P(value < price) = 99.1%: a model that disagrees with the market in 99% of its scenarios is more
likely to be too narrow than the market is to be wrong. The report walks through each revision and its
effect, with the full assumptions, sources and limitations: [docs/ASML_REPORT.md](docs/ASML_REPORT.md).

## Dashboard

Every assumption can be edited, along with the number of iterations, the seed and ρ. Each page shows the
statistics with their standard errors, the distribution of outcomes, a tornado chart and a CSV export.
The investment-project page adds the cumulative probability curve and the achieved-correlation check;
the ASML page adds results by market regime, a choice of terminal-value method, a reverse DCF, a football
field against peer multiples and analyst targets, a comparison with earlier versions of the model and the
central-scenario cash flows.

## Project structure

```
src/mc_valuation/
    assumptions.py    inputs (base case, distributions, correlation, seed), kept separate from the code
    distributions.py  Normal, PERT and PERT mixtures: sampling, inverse CDF (ppf), fitting on data
    model.py          FCF, vectorised NPV, break-even
    correlation.py    Gaussian copula: Cholesky, correlation-matrix checks (positive semi-definite)
    simulation.py     vectorised simulations (no loop over iterations)
    summary.py        Mean, SD, P5, P50, P95, P(NPV < 0) and standard errors
    validation.py     Excel reference results and statistical Python-vs-Excel tests
    asml/             sourced assumptions, three-stage DCF, simulation, tornado, reverse DCF, peer multiples
scripts/run_validation.py   validation tables and charts (results/)
scripts/run_asml.py         ASML valuation results and chart
Investment_project_NPV.py   dashboard, investment-project page
pages/ASML_valuation.py     dashboard, ASML page
tests/                      pytest suite (49 tests)
docs/                       validation findings, ASML report, code walkthrough
excel/                      Excel reference model
```

## Getting started

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

pytest                                    # 49 tests, including base-case NPV = €33,973.09
python scripts/run_validation.py          # Excel vs Python at 5,000 and 1,000,000 iterations
python scripts/run_asml.py                # ASML Monte Carlo valuation
streamlit run Investment_project_NPV.py   # dashboard ("ASML valuation" page in the sidebar)
```

## Tech stack

Python · NumPy · SciPy · pandas · Matplotlib · Plotly · Streamlit · pytest · Excel

A module-by-module explanation of the code is in [docs/CODE_WALKTHROUGH.md](docs/CODE_WALKTHROUGH.md).

## Disclaimer

The ASML valuation is an analytical exercise based on public information and on stated assumptions. It
is not investment advice.

---

Yacine Haddouche
