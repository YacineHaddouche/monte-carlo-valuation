# ASML valuation and Monte Carlo toolkit

[![Live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://monte-carlo-valuation.streamlit.app)
[![tests](https://github.com/YacineHaddouche/monte-carlo-valuation/actions/workflows/tests.yml/badge.svg)](https://github.com/YacineHaddouche/monte-carlo-valuation/actions/workflows/tests.yml)

What is a share of ASML worth, and what does its price assume? This project answers with a DCF, six trading peers and one million
simulated scenarios, in Excel and in Python.

**Start here:** [2-page investment memo](docs/ASML_MEMO.pdf) · [Excel model](excel/asml_dcf_model.xlsx) ·
[live dashboard](https://monte-carlo-valuation.streamlit.app) · [full report](docs/ASML_REPORT.md)

## The answer

ASML closed at €1,295 on 21 December 2026, hours before the US Congress passed new export controls on chip machines for China.

| Case | Value per share | Against the price | P(value < price) |
| --- | --- | --- | --- |
| DCF, no new export controls | €1,461 | +13% | 32.5% |
| DCF, 10% of sales lost to the controls | €1,283 | −1% | 56.1% |
| Peers, median of EV/EBITDA, EV/EBIT and P/E 2027 | €997–1,038 | −23% to −20% | |

**The price already assumes that China is cut**: it equals the central value with 9.3% of sales lost for good. Peers do not
support paying more, since ASML trades 25–31% above their median multiples. Our view is neutral.

![Football field](results/asml_football_field.png)

## How it works

1. **Revenue** is built from the market: chipmakers' equipment spending in 2030 × ASML's share of each dollar.
2. **Free cash flow** runs to 2050, with a growth period of uncertain length, then a terminal value tied to the return on new
   capital (27% of enterprise value).
3. **Ten drivers are uncertain.** Each follows a justified distribution, and one million scenarios give a probability
   instead of a single number.
4. **Cross-checks**: exit multiple, reverse DCF, six peers calendarised to 2027, analyst targets.
5. **Stress test**: export controls on China, kept apart because it is an event, not a forecast.

Every assumption has a source in the [Inputs sheet](excel/asml_dcf_model.xlsx) and in the [report](docs/ASML_REPORT.md). Excel
and Python give the same value to the cent, and a test checks it at every push.

**The forecast is on record.** In October 2026 the model gave a 59.5% probability that the share was worth less than its €1,464
price. It has since lost 11.5%. The [report](docs/ASML_REPORT.md#8-track-record) reviews that call, including what it got wrong.

## Where the method comes from: an investment project

The Monte Carlo engine was first built and validated on a simple textbook case: €800,000 invested, five years of cash flows, no tax or
working capital.

| | Base case | Simulation (1,000,000 iterations) |
| --- | --- | --- |
| NPV | €33,973 | mean −€15,688, P(NPV < 0) = 55.8% |

The base case looks profitable. Once the price is skewed to the downside, volume is capped by capacity, and price and demand
are correlated (Gaussian copula, ρ = −0.5), the project does not cover its cost of capital on average. Python matches the
[Excel version](excel/monte_carlo_model.xlsx) within sampling error: see [docs/VALIDATION.md](docs/VALIDATION.md).

## Project structure

```
docs/       memo (PDF and Word), full report, validation, code walkthrough
excel/      ASML DCF model (live formulas) and the investment-project Monte Carlo
src/        mc_valuation: distributions, copula, simulation; asml/: assumptions, DCF, peers
scripts/    run_asml.py, build_excel_model.py, run_validation.py
dashboard/  the two Streamlit pages (entry point: Investment_project_NPV.py)
tests/      pytest suite (58 tests), run by GitHub Actions
results/    tables and charts
```

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

pytest                                    # includes Excel against Python
python scripts/run_asml.py                # one million scenarios, about two minutes
streamlit run Investment_project_NPV.py   # dashboard
```

Python 3.12 or later. A module-by-module explanation is in [docs/CODE_WALKTHROUGH.md](docs/CODE_WALKTHROUGH.md).

## Credits

Yacine Haddouche.

The valuation is an analytical exercise based on public information. It is not investment advice. Code under the
[MIT licence](LICENSE).
