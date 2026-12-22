# Code walkthrough

This guide follows a simulation from the assumptions to the chart. For each module, it covers what the
module does and which lines matter.

## Overview

```
assumptions.py ──► distributions.py ──► simulation.py ──► model.py (NPV) ──► summary.py ──► validation.py
                   correlation.py ────┘                                         │
                                                                                 └──► dashboard/investment_project.py
asml/     reuses distributions.py, correlation.py and the same vectorised approach for a DCF.
```

**Core idea: vectorisation.** There is never a `for` loop over scenarios. Each variable is a NumPy array
of n values (one per scenario), and a single line of arithmetic processes all n scenarios at once. For
example, `volume * (price - variable_cost)` multiplies two arrays of one million values element by
element. This is the equivalent of an Excel column filled down, and it runs orders of magnitude faster
than a Python loop.

---

## 1. `assumptions.py`: the inputs

- `@dataclass(frozen=True)` groups named values (`BASE_CASE.price`, `BASE_CASE.discount_rate`…).
  `frozen=True` makes them read-only, so no calculation can change an assumption by accident.
- `800_000.0`: the underscore is only a thousands separator for readability.
- `JUSTIFIED_INPUTS.variable_cost = normal_params_from_data(HISTORICAL_VARIABLE_COSTS)`: the Variable
  cost parameters are not typed in by hand. They are **computed** from the 8 historical data points.
- `DEFAULT_SEED = 42`: the seed sets the starting point of the random generator. Same seed ⇒ same draws ⇒
  reproducible results.

Keeping the inputs separate from the code works like an "Inputs" sheet in Excel. A scenario can be
changed without touching the formulas.

## 2. `distributions.py`: probability distributions

- `NormalParams` and `PertParams` hold the parameters of each distribution. `__post_init__` checks that
  they are consistent (SD > 0; min ≤ mode ≤ max) as soon as they are created.
- **PERT**: `alpha = 1 + 4 × (mode − min) / (max − min)` and `beta = 1 + 4 × (max − mode) / (max − min)`.
  With (44, 50, 52), α = 4 and β = 2. Since α > β, the mass sits towards the top of the range and the
  tail stretches downwards: this is a downside-skewed risk.
- `sample_pert`: `rng.beta(α, β)` draws a Beta between 0 and 1, then `min + (max − min) × draw` rescales
  it to the range 44 to 52.
- `normal_params_from_data`: `values.std(ddof=1)`. By default `np.std` divides by n (= `STDEV.P`).
  `ddof=1` divides by n − 1 (= `STDEV.S`), which is the right choice when estimating from a sample.
  Without it, the SD would be 1.164 instead of 1.244.
- `normal_ppf` and `pert_ppf`: the *ppf* (percent point function) is the inverse CDF. Given a probability
  u ∈ (0, 1), it returns the value x such that P(X ≤ x) = u. These are the equivalents of Excel's
  `NORM.INV` and `BETA.INV`, and they implement step 4 of the copula.

## 3. `model.py`: NPV

- `discount_factors`: `t = np.arange(1, years + 1)` creates [1, 2, 3, 4, 5], then `1 / (1 + r) ** t`
  computes the five discount factors at once.
- `annuity_factor`: the sum of the discount factors (≈ 3.7908 at 10% over 5 years), i.e. the present
  value of €1 received every year for 5 years.
- `npv = fcf × annuity_factor − initial_investment`. This shortcut holds **because one draw applies to all
  5 years**: the FCF is the same every year. 220,000 × 3.7908 − 800,000 = €33,973.09.
- `npv_from_cash_flows`: the same calculation year by year, with t = 0 for the investment. A test checks
  that both methods agree. Excel's `NPV()` discounts from the first flow (first flow at t = 1), while
  `numpy_financial.npv` puts the first flow at t = 0. Here t = 0 is explicit, so there is no ambiguity.
- `break_even_price`: find the FCF that sets NPV to zero, FCF* = I / annuity factor = €211,038, then solve
  V × (P − VC) − FC = FCF* for P. Result: €49.40.

## 4. `correlation.py`: the Gaussian copula

The four steps, in order:

1. `rng.standard_normal(size=(n, 3))`: three columns of **independent** standard normals.
2. `independent @ lower.T`: correlation through Cholesky. `np.linalg.cholesky(C)` returns the triangular
   matrix L such that L × Lᵀ = C. For each scenario, x = L × z. `@` is the matrix product, and
   `Z @ Lᵀ` handles every row at once. With two variables, this reproduces the familiar formula
   X₂ = ρ·Z₁ + √(1 − ρ²)·Z₂.
3. `stats.norm.cdf(...)`: U = Φ(X) turns each normal into a probability between 0 and 1. The dependence
   is preserved because Φ is increasing.
4. In `simulation.py`, `pert_ppf(U₁)` and `normal_ppf(U₂)` give each variable its own distribution.

The order matters: the standard normals are correlated *before* the distributions are applied.
Correlating PERT and Normal draws after the fact would not make sense.

The matrix is 3×3 (Price, Demand, VC), with zeros for VC. The Variable cost goes through the same
mechanism but stays independent, and testing a different correlation structure only requires a new
matrix.

Before Cholesky, `validate_correlation_matrix` checks that the matrix is square, symmetric, has a
diagonal of 1, contains values between −1 and 1, and is **positive semi-definite** (all eigenvalues ≥ 0,
via `np.linalg.eigvalsh`).

## 5. `simulation.py`: the three simulations

- `rng = np.random.default_rng(seed)`: NumPy's modern generator, created once and passed to every
  sampling function.
- `volume = np.minimum(demand, project.capacity)`: an element-wise comparison, like `=MIN()` filled down
  in Excel. The cap applies to units *sold*, not to drawn demand. Both columns are kept, because the
  correlation is checked on drawn demand.
- Each function returns a `pd.DataFrame` with one row per scenario and one column per variable, plus the
  NPV. This is the equivalent of an Excel Data Table.
- `achieved_correlation`: `np.corrcoef(price, demand)[0, 1]`. `corrcoef` returns a 2×2 matrix whose
  element [0, 1] is the correlation between the two variables. It comes out around −0.49 for a −0.5
  target: the non-linear PERT transformation slightly attenuates the Pearson correlation.

## 6. `summary.py`: statistics

| Statistic | Code | Excel equivalent |
| --- | --- | --- |
| Mean NPV | `values.mean()` | `AVERAGE` |
| Standard deviation | `values.std(ddof=1)` | `STDEV.S` |
| P5 / P50 / P95 | `np.percentile(values, [5, 50, 95])` | `PERCENTILE.INC` |
| P(NPV < 0) | `(values < 0).mean()` | `COUNTIF(<0) / n` |
| SE of probability | `√(p(1 − p) / n)` | same |
| SE of mean | `sd / √n` | same |

`(values < 0)` creates an array of True/False values. Python counts True as 1 and False as 0, so its
mean is the share of scenarios with a negative NPV.

## 7. `validation.py` and `scripts/run_validation.py`

- `EXCEL_REFERENCE`: the Excel results, stored for automatic comparison.
- `z_score`: the gap divided by the combined SE √(SE₁² + SE₂²). |z| < 2 ⇒ consistent.
- `run_validation.py` prints everything in the terminal and saves the CSV files and the histogram to
  `results/`. The findings are written up in [VALIDATION.md](VALIDATION.md).

## 8. `dashboard/`: the two pages

- `Investment_project_NPV.py` is only the entry point: `st.navigation` lists the two pages and opens ASML first. It keeps its
  old name because the hosted app points to it.

- Streamlit reruns the whole script on every interaction. `@st.cache_data` stores the result of
  `run_simulation` for a given set of inputs, so the simulation only reruns when a parameter changes.
- `st.sidebar` holds the inputs, `st.metric` shows the key figures, and `st.tabs` creates the tabs.
- **Tornado chart**: for each input, the NPV at its P5 and then at its P95, with the others at their
  central value. This is deliberately a one-input-at-a-time analysis: it ranks the sources of risk but
  ignores correlations, unlike the simulation.
- **Cumulative probability**: for each NPV value x, the probability that NPV ≤ x. P(NPV < 0) can be read
  directly at x = 0.

## 9. `asml/`: the three-stage DCF

The same logic, applied to a listed company. The NPV is replaced by a DCF and a value per share, and
P(NPV < 0) is replaced by P(value < share price).

**`assumptions.py`.** Every number carries its source as a comment (2025 annual report page or note, Q3
2026 guidance, SEMI forecasts, analyst consensus, Euronext price, Damodaran's implied premium). The module
has five blocks:

- `MarketData`: share price, number of shares, cash, debt, leases, non-operating assets, dividends paid
  since the balance-sheet date, EUR/USD;
- `OperatingAssumptions`: what is treated as certain (2026 guidance, 2027 consensus revenue, tax rate,
  capex and D&A ratios, horizon of 25 years, long-run return on new capital `terminal_ronic`,
  terminal-value method, mid-year discounting);
- `UncertainInputs`: the ten simulated drivers;
- `EXPORT_CONTROL_REVENUE_LOSS`: the 10% of sales lost in the China stress test;
- `FIRST_VERSION` to `FOURTH_VERSION`: the settings, market data and results of the earlier versions, kept so that the dashboard
  and the report can show how each change moved the value. `OCTOBER_INPUTS` and `OCTOBER_MARKET` freeze the October forecast.

`net_cash = cash − debt − lease_liabilities`. ASML holds more cash than debt, so net cash is *added* to the
Enterprise Value. Leases count as debt because their payments are a fixed financial commitment.

**`PertMixture` (in `distributions.py`).** The WFE market in 2030 is a weighted mixture of three PERTs, one
per regime (downturn, base, AI super-cycle). Its CDF is the weighted sum of the regimes' CDFs
(`mixture_cdf`). There is no formula for its inverse, so `mixture_ppf` tabulates the CDF on 20,001 points
and inverts it with `np.interp(probabilities, cdf, grid)`, swapping the roles of x and y. This keeps the
mixture compatible with the copula, which needs an inverse CDF for every driver.

**`model.py`.**

- `_column` turns an array of n scenarios (shape `(n,)`) into a column (shape `(n, 1)`). Multiplied by an
  array of 25 years (shape `(25,)`), NumPy automatically produces an `(n, 25)` matrix: one row per
  scenario, one column per year. This is **broadcasting**, and it needs no loop over scenarios or years.
- `cost_of_capital`: CAPM, `Rf + β × ERP`. Debt is negligible, so the WACC equals the cost of equity.
- `revenue_2030_from_market`: WFE market in $ × ASML revenue per $ of WFE ÷ EUR/USD gives revenue in €.
- `fade_weights`: the share of the 2031 extra growth still present each year. With an end year of 2040:
  1, 0.9 … 0.1 over 2031–2040, then 0. `np.clip` keeps it between 0 and 1, so one formula handles every
  simulated end year, fractional ones included (a fade of 12.6 years is fine).
- `revenue_path`: 2026 is the guidance and 2027 the consensus; from 2027 to 2030,
  `start × (target / start) ** step` with `step` = 0, ⅓, ⅔, 1 gives constant growth that lands exactly on
  the 2030 driver. From 2031, growth = perpetual + (2031 growth − perpetual) × fade weight, and
  `np.cumprod` compounds it year after year. `np.broadcast_to` gives every input the same shape first, so a
  single revenue can be combined with an array of end years.
- `ramp`: moves the gross margin and the cost ratio linearly from their 2026 value to their 2030 value,
  then keeps them flat.
- `free_cash_flows`: EBIT = sales × (gross margin − cost ratio); NOPAT = EBIT − tax; FCF = NOPAT + D&A −
  capex − working capital. Working capital is invested on each *additional* euro of sales, so the
  previous year's revenue is needed (2025 actual for 2026).
- `terminal_multiple` and `terminal_value`: the **value-driver formula**
  `NOPAT × (1 − g / RONIC) / (WACC − g)`. To grow at g, a company must reinvest g / RONIC of its profits;
  only the rest is paid out as free cash flow. Two tests pin it down: with g = 0 it is a plain perpetuity
  `NOPAT / WACC`, and with RONIC = WACC growth adds no value. The same function also offers an exit
  multiple (`multiple × NOPAT`) as a cross-check, and the first version's Gordon growth on the last FCF.
- `enterprise_value`: the sum of discounted FCFs plus the discounted terminal value. A test checks that a
  growing perpetuity gives back `FCF / (WACC − g)`. With `mid_year=True` the result is multiplied by
  `(1 + WACC) ** 0.5`: each flow arrives six months earlier than 31 December. `mid_year_terminal=False` leaves the terminal
  value out of this shift. `value_per_share` uses it for the exit multiple, which is a price paid on 31 December, whereas the
  value-driver formula values flows that also arrive mid-year.
- `value_per_share`: equity value at 31 December 2025 per share, then **rolled forward** to the share-price
  date: `× (1 + WACC) ** (355 / 365)` for the time value, minus the dividends paid in between. Without it,
  a December 2025 value would be compared with a December 2026 price.

**`simulation.py`.**

- The same copula, with a 10×10 matrix where only the WFE market–Gross margin pair is set to ρ.
  `inverse_distribution` picks `mixture_ppf`, `pert_ppf` or `normal_ppf` depending on the distribution
  type. The WACC and the implied terminal multiple are then computed for each scenario.
- `value_scenarios`: values a set of drivers; a `"wacc"` entry overrides `Rf + β × ERP` and a
  `"revenue_2030"` entry overrides WFE × share ÷ EUR/USD, which the reverse DCF and the earlier versions use.
- `regime_table`: reruns the simulation inside each WFE market regime, to see which regime the price needs.
- `tornado_table`: one driver at a time moves from its P5 to its P95.
- `implied_value` (**reverse DCF**): `optimize.brentq(gap, lower, upper)` finds the value x such that
  `value_per_share(x) − share_price = 0`, as long as the function changes sign between `lower` and
  `upper`. This answers the question "what does the market assume?".
- `model_bridge`: the central value under the first version, then after each change (longer fade,
  value-driver terminal value, WACC from its components, mid-year discounting, 2027 consensus, simulated
  end of the high-growth period, revenue from the WFE market, then each Q3 2026 update: roll-forward date,
  2026 guidance, 2027 consensus, mature cost ratio, Bund yield, exchange rate, and finally beta and the December
  market data), so each step's effect can be
  read separately. Each step carries its own operating assumptions *and* market data.

- `export_control_scenarios` (**stress test**): takes scenarios already drawn and removes a share of sales from 2027. If costs do not
  adjust, the cost ratio is divided by `1 − loss`: the same euros of R&D weigh on fewer sales. The scenarios are the same with
  and without the controls, so the difference comes only from the controls, not from chance.
- `forecast_review`: reruns the October inputs, moves only the date, and finds where the new share price falls in that distribution.

**`comparables.py`.** Each peer is a `Company` with its price, its consensus for two fiscal years and the source's market value.
`calendar_2027` weights the two fiscal years by their months in 2027: a company closing in June has 6/12 of each.
`multiples` rebuilds EV from the 21 December price. `peer_implied_values` goes back from a multiple to ASML's value per share:
multiple × ASML's metric − net debt, divided by the number of shares. A test checks that ASML's own multiple returns its own
price. `football_field` lines up low / central / high values for each method next to the share price.

**`scripts/build_excel_model.py`** writes the Excel model. Inputs come from `assumptions.py`; everything else is an Excel formula. The
sensitivity tables use one row per case on the `Scenarios` sheet, instead of Excel data tables, so they also work in Google
Sheets and Numbers.

## 10. Tests (`tests/`)

`pytest` automatically runs every function whose name starts with `test_`. `pytest.approx` compares
decimal numbers with a tolerance, because floating-point arithmetic is never exact to the last digit. The
key tests are:

- base-case NPV = €33,973.09 (non-regression: if someone breaks the formula, the test fails);
- PERT mean ≈ €49.33; α = 4, β = 2; sample SD of the Variable cost = 1.2443;
- achieved correlation ≈ target for ρ ∈ {−0.5, 0, +0.5}; an impossible matrix is rejected;
- units sold ≤ capacity, while drawn demand can exceed it;
- same seed ⇒ same results. For independent normals, the simulated mean matches the base-case NPV
  within 4 SE, because the model is linear in each input and the inputs are independent and centred on
  the base case;
- ASML: revenue path hitting the guidance, the consensus and the 2030 driver; growth fading to the perpetual rate; growing-perpetuity
  check; the exit multiple discounted at year-end; the four earlier versions (€1,068, €1,210, €1,274, €1,428) reproduced
  exactly; calendarised peers; the stress test; a reverse DCF that reproduces the share price;
- Excel and Python give the same value per share, stress-test value and peer values (`tests/test_excel_model.py`);
- both dashboard pages run without error.
