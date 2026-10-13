# ASML: how likely is the share to be worth less than its price?

*Three-stage DCF valuation with Monte Carlo simulation, cross-checked against peer multiples and analyst
targets · financials from the 2025 Annual Report (US GAAP), 2026 guidance from the Q2 2026 results, share
price at 2 October 2026*

## 1. Question and short answer

ASML is the sole supplier of EUV lithography systems, the machines needed to print the most advanced
chips. In 2025 it reported €32.7bn of sales (+15.6%), a 52.8% gross margin and €9.6bn of net income. In
July 2026 it raised its 2026 sales guidance to €43–45bn on the back of AI-driven demand, and announced a
further 30% increase in EUV capacity for 2027. The share closed at €1,653 on 2 October 2026, a market
capitalisation of about €637bn, or roughly 46 times our estimate of 2026 operating profit after tax (NOPAT).

A single-scenario DCF hides how much this price depends on a few assumptions. We therefore simulate
1,000,000 scenarios in which ten value drivers move at the same time, each following a justified
probability distribution. The question is: **what is the probability that the intrinsic value per share
is below the share price?**

**Answer: 91.6%** (standard error 0.03 point). The central scenario gives €1,274 per share, the median
€1,216, and 8.4% of scenarios exceed the share price. With an exit-multiple terminal value the probability
falls to 84.7%.

The DCF and the market do not disagree about ASML's quality; they disagree about the price of time. ASML
trades at **31.7x its 2027 consensus EPS, in line with its peers** (Applied Materials, Lam Research and
KLA: median 32.7x). The whole semiconductor-equipment sector is priced for a long AI investment cycle. Our
DCF, built only from sourced assumptions, needs one of the following to reach the price: **€97bn of revenue
in 2030** (central: €73bn), **above-perpetual growth until 2065** (central: 2042), or a **WACC of 7.3%**
(central: 8.7%).

## 2. Model

**Scope.** Nominal-euro DCF. Year 0 is 31 December 2025, the date of the latest annual balance sheet.
The model has three stages:

1. **2026–2030, explicit forecast.** Revenue is €44bn in 2026 (midpoint of the updated guidance) and
   €54.7bn in 2027 (analyst consensus), then grows at a constant rate up to the simulated 2030 level.
   The gross margin moves from 55% (2026 guidance) and the R&D + SG&A ratio from 17.0% (H1 2026 actual)
   to their simulated 2030 levels.
2. **From 2031, high-growth period.** Revenue grows at the simulated 2031 rate, which fades linearly to the
   perpetual growth rate by a **simulated end year** (between 2036 and 2050), then stays at the perpetual
   rate. Margins stay at their 2030 level. Explicit cash flows run to 2050.
3. **Terminal value at the end of 2050**, by the value-driver formula:

   TV = NOPAT₂₀₅₁ × (1 − g / RONIC) / (WACC − g)

   Growing at g requires reinvesting g / RONIC of profits each year, where RONIC is the return on new
   invested capital. ASML earned about 106% on its invested capital in 2025 (NOPAT of €9.3bn on €8.8bn),
   flattered by customer prepayments. In perpetuity we assume 40%: still far above the cost of capital
   (the EUV monopoly), but well below today's level.

**Revenue 2030 is built from the market ASML sells into.**

Revenue 2030 (€) = WFE market 2030 ($) × ASML revenue per $ of WFE ÷ EUR/USD

WFE (wafer fab equipment) is what chipmakers spend on fab tools. Splitting revenue this way separates two
questions: how much the industry will invest (the AI cycle), and how much of each dollar goes to
lithography (the technology: EUV layers, High-NA). Each part can be checked against an outside source:
SEMI's market forecasts on one side, ASML's history on the other.

| | 2024 | 2025 | 2026 |
| --- | --- | --- | --- |
| WFE market (SEMI) | $104.3bn | $116.9bn | $143.9bn (forecast) |
| ASML total net sales | €28.3bn | €32.7bn | €44bn (guidance) |
| EUR/USD (average) | 1.08 | 1.13 | 1.15 |
| **ASML revenue per $ of WFE** | **29%** | **32%** | **35%** |

**Cash flows, for each year.**

- **EBIT** = sales × (gross margin − R&D and SG&A ratio). R&D and SG&A already include depreciation.
- **Tax** at 17%, the 2026 effective-rate guidance. NOPAT = EBIT − tax.
- **FCF** = NOPAT + D&A − capex − investment in working capital, with:
  - D&A at 3.5% of sales (3.1% in 2025);
  - capex (property, plant, equipment and intangibles) at 5.0% of sales (5.0% in 2025, 7.4% in 2024);
  - working capital at 10% of each additional euro of sales. Inventories (€11.4bn) are largely funded by
    customer prepayments (€19.4bn of contract liabilities), which unwound in H1 2026.
- FCFs are discounted at the WACC with the **mid-year convention**: cash comes in throughout the year, not
  on 31 December, so the end-of-year DCF value is multiplied by (1 + WACC)^0.5.

**WACC.** Cost of equity by the CAPM, Rf + β × ERP, with each component simulated. Debt is under 1% of
value, so the WACC equals the cost of equity.

**From Enterprise Value to value per share.**

- Add net cash at 31 December 2025: €13.32bn of cash and short-term investments − €4.39bn of debt
  (Eurobonds and borrowings) − €0.25bn of leases = **€8.68bn**.
- Add non-operating assets at book value: the 24.9% stake in Carl Zeiss SMT (€0.82bn) and equity
  investments, mainly Mistral AI (€1.32bn).
- Divide by the 385.4m shares outstanding at 31 December 2025.
- Roll the result forward to the share-price date: grow it at the cost of capital for 9 months, then
  subtract the €6.18 of dividends per share paid in between (€1.60 + €2.70 + €1.88).

**Consistency with reported figures and with the consensus.** The central scenario gives a 2026 FCF of
€12.1bn, against €11.0bn of free cash flow reported for 2025. Its NOPAT per share is €36.0 in 2026 and
€46.5 in 2027, against consensus EPS of €38.47 and €52.22. Part of the gap is interest income and
buybacks, which the consensus EPS includes and NOPAT per share does not; the rest is margins: our gross
margin rises linearly to 2030, while analysts expect a faster EUV-mix gain. **The model is therefore
slightly more conservative than the consensus on 2026–2027 profits.**

## 3. Uncertain drivers and distributions

| Driver | Distribution | Parameters | Rationale |
| --- | --- | --- | --- |
| WFE market 2030 | Mixture of three PERTs | Downturn 20%: $150 / 175 / 200bn · Base 55%: $195 / 220 / 245bn · AI super-cycle 25%: $240 / 265 / 300bn | SEMI expects $143.9bn in 2026, then +21.8% in 2027 and +14.1% in 2028, about $200bn in 2028. Downturn: AI capex digestion and tighter export controls on China (WFE has fallen 15–25% from peak to trough in past cycles). Base: growth slows to about 5% a year after 2028. Super-cycle: about 15% a year continues. |
| ASML revenue per $ of WFE | PERT | 33% / 38% / 42% | 29% → 32% → 35% from 2024 to 2026: more EUV layers per wafer, High-NA systems at about twice the price of low-NA EUV, a growing installed base. Downside: a memory-heavy or China-heavy mix (China can only buy DUV). |
| Gross margin 2030 | PERT | 54% / 59% / 62% | Company target for 2030: 56–60%. 52.8% in 2025, 54–56% guided for 2026. |
| R&D + SG&A / sales (mature) | Normal | mean 15%, SD 1.5% | 18.2% in 2025, 17.0% in H1 2026: costs grow more slowly than sales. |
| Revenue growth in 2031 (fading) | PERT | 0% / 8% / 14% | Semiconductor equipment is cyclical: a flat period after the AI build-out is possible. |
| End of the high-growth period | PERT | 2036 / 2042 / 2050 | How long the technology lead keeps ASML growing faster than the economy. 2036: High-NA is the last generation and competitors (Chinese EUV programmes, nanoimprint) catch up. 2042: one more generation, Hyper-NA (numerical aperture 0.75, in research), carries the lead about a dozen years past 2030. 2050: Hyper-NA plus AI-driven compute demand keep chips growing faster than GDP for two decades. |
| Perpetual growth | PERT | 1.5% / 2.5% / 3.5% | About inflation (2%) plus a share of real growth in chip demand. |
| Risk-free rate | Normal | mean 3.6%, SD 0.25% | 10-year Bund yield: 3.62% on 29 September 2026. |
| β | PERT | 1.0 / 1.2 / 1.45 | From 1.15 (1-year raw) to 1.43 (5-year, Blume-adjusted). |
| Equity risk premium | PERT | 3.75% / 4.25% / 5.5% | Mode at the implied premium of 4.23% (Damodaran, January 2026); 5.5% at the top of the range used by practitioners. |

The resulting revenue 2030 has a central value of €72.7bn ($220bn × 38% ÷ 1.15), in line with the few
available analyst estimates for 2030 (about €74.5bn), and a P5–P95 range of €55–92bn. The WACC has a central value
of 8.7% and a P5–P95 range of 8.0–9.9%. The high-growth period ends between 2038 and 2047 in 90% of the
scenarios.

**One draw applies to the whole horizon**: the model captures uncertainty about the level of each
driver, not year-to-year cycles.

**Correlation.** The WFE market and the gross margin are linked through a Gaussian copula (Cholesky, then
U = Φ(X), then each inverse distribution), with **ρ = +0.5**: ASML's own targets pair low revenue with low
margin (€44bn ↔ 56%) and high revenue with high margin (€60bn ↔ 60%), through operating leverage and the
EUV mix. We also test ρ = 0 and ρ = +0.8. The other drivers are independent.

## 4. Results (1,000,000 iterations, seed 42)

![Value-per-share distribution and tornado chart](../results/asml_valuation.png)

| Statistic | Value |
| --- | --- |
| Value, central scenario (modes and means) | €1,274 |
| Mean value per share (SE) | €1,247 (€0.28) |
| Standard deviation | €278 |
| P5 / P50 / P95 | €848 / €1,216 / €1,752 |
| **P(value < share price of €1,653)** | **91.6%** (SE 0.03 pt) |

**Within each WFE market regime** (each simulated on its own, the other drivers unchanged):

| Regime | Probability | Mean revenue 2030 | Mean value per share | P(value < price) |
| --- | --- | --- | --- | --- |
| Downturn | 20% | €57.6bn | €1,011 | 99.7% |
| Base | 55% | €72.4bn | €1,232 | 95.8% |
| AI super-cycle | 25% | €87.7bn | €1,462 | 78.4% |

**Reading the results.**

1. **The share price sits in the right tail of the DCF.** Most scenarios above it are super-cycle
   scenarios, and even within that regime 78% stay below the price: the market pays for a super-cycle
   *and* a low cost of capital or a very long period of high growth.
2. **Terminal value no longer dominates.** With explicit flows to 2050, it accounts for 27% of the central
   Enterprise Value (€452bn), against 48% in the second version and 61% in the first. The value-driver
   formula implies about 15x next-year NOPAT (P5–P95: 12.5x–17.6x), a mature-company multiple reached only
   in 2051.
3. **The correlation barely changes the answer.** A positive WFE–margin correlation widens the spread (SD
   €266 → €285 from ρ = 0 to ρ = +0.8), but P(value < price) only moves from 92.5% to 91.1%.

**Terminal-value cross-check.** Replacing the value-driver formula with an exit multiple of 20x next-year
NOPAT gives a central value of €1,383, a mean of €1,355 and **P(value < price) = 84.7%**.

## 5. Cross-check: what do multiples and analysts say?

A DCF says what a company is worth given explicit assumptions. Multiples say what the market pays for
comparable companies. Putting them side by side shows whether a gap comes from ASML or from the sector.

**Peer multiples** (12 October 2026 close):

| | Forward P/E | Trailing P/E | EV / EBIT |
| --- | --- | --- | --- |
| Applied Materials | 28.2x | 42.9x | 40.8x |
| Lam Research | 32.7x | 53.7x | 47.1x |
| KLA | 35.0x | 52.0x | 44.0x |
| **Peer median** | **32.7x** | **52.0x** | **44.0x** |
| ASML | 31.7x | 55.7x | 46.9x |

Forward P/E = share price / next fiscal year's consensus EPS. ASML trades **in line with its peers**,
slightly below their median on forward earnings, even though it is the only monopoly of the group.

![Football field](../results/asml_football_field.png)

| Method | Low | Central | High |
| --- | --- | --- | --- |
| DCF Monte Carlo, value-driver terminal value (P5 / P50 / P95) | €848 | €1,216 | €1,752 |
| DCF Monte Carlo, exit-multiple terminal value (P5 / P50 / P95) | €928 | €1,325 | €1,887 |
| Peer forward P/E × 2027 consensus EPS of €52.22 (lowest / median / highest peer) | €1,474 | €1,706 | €1,826 |
| Analyst price targets, in € and discounted back one year (low / median / high, 42 analysts) | €692 | €1,752 | €2,314 |

**Reading the football field.** Relative valuation and analyst targets bracket the share price; the DCF
sits below it. The two views answer different questions. Multiples say ASML is not expensive *relative to
its sector*. The DCF says the sector as a whole is priced above what sourced long-run assumptions justify
at an 8.7% cost of capital. Both can be true: a year earlier (October 2025), Applied Materials and Lam
Research traded at about 22–23x forward earnings and KLA at about 30x; they are now at 28–35x.

## 6. Sensitivities: what does the market assume?

**Tornado chart.** Each driver moves from its P5 to its P95, the others staying at their central value:

| Driver | Driver P5 → P95 | Value per share | Swing |
| --- | --- | --- | --- |
| WFE market 2030 | $168bn → $277bn | €1,007 → €1,564 | €556 |
| Revenue growth 2031 (fading) | 3.2% → 11.9% | €1,048 → €1,499 | €451 |
| β | 1.07 → 1.35 | €1,402 → €1,148 | €254 |
| Equity risk premium | 3.9% → 4.9% | €1,369 → €1,116 | €253 |
| Risk-free rate | 3.2% → 4.0% | €1,369 → €1,191 | €178 |
| ASML revenue per $ of WFE | 35.0% → 40.6% | €1,184 → €1,349 | €165 |
| End of the high-growth period | 2038 → 2047 | €1,203 → €1,358 | €155 |
| Perpetual growth | 1.9% → 3.1% | €1,205 → €1,356 | €151 |
| R&D + SG&A / sales | 12.5% → 17.5% | €1,341 → €1,206 | €136 |
| Gross margin 2030 | 56.1% → 61.0% | €1,194 → €1,328 | €134 |

The **size of the 2030 market** dominates, followed by growth after 2030 and by the three components of the
cost of capital.

**Reverse DCF.** We solve for the value of each driver that exactly justifies the €1,653 share price, with
the others at their central value (`scipy.optimize.brentq`):

- **2030 revenue of €97bn** (central: €72.7bn), i.e. a WFE market of about $295bn at a 38% share: the top
  of the super-cycle regime;
- or **14.1% revenue growth in 2031**, fading to the perpetual rate by 2042 (central: 8%);
- or **growth above the perpetual rate until 2065** (central: 2042), more than 35 years of technology lead
  after 2030;
- or a **WACC of 7.3%** (central: 8.7%), i.e. a β of about 0.9 with our risk-free rate and premium.

Taken one at a time, each of these is at or beyond the edge of what the sources support. The price is
more plausibly explained by a combination: a strong cycle, a long technology lead, and investors applying a
lower discount rate to a monopoly than the CAPM gives.

## 7. How the model evolved

A model that disagrees with the market in 99% of its scenarios is more likely to be too narrow than the
market is to be wrong. The model was revised twice. Each change below has its own justification; none was
chosen to reach the share price, and the conclusion still points the same way.

| Step | Value per share | Change |
| --- | --- | --- |
| First version: 10-year DCF, Gordon growth on the 2035 FCF, WACC 9.0% | €1,068 | |
| Fade period extended to 2040 (three-stage DCF) | €1,158 | +€90 |
| Terminal value by the value-driver formula (RONIC 40%) | €1,150 | −€7 |
| Second version: WACC built from Rf + β × ERP (8.7%) | €1,210 | +€60 |
| Mid-year discounting | €1,260 | +€51 |
| 2027 revenue at the analyst consensus (€54.7bn) | €1,267 | +€7 |
| High-growth period to 2042 (simulated end year, mode) | €1,309 | +€42 |
| Revenue 2030 from WFE × ASML share (€72.7bn instead of €75bn) | €1,274 | −€36 |

| | First version | Second version | Current model |
| --- | --- | --- | --- |
| Value, central scenario | €1,068 | €1,210 | €1,274 |
| Mean value per share | €1,083 | €1,210 | €1,247 |
| P5 / P95 | €795 / €1,440 | €766 / €1,796 | €848 / €1,752 |
| P(value < price) | 99.1% | 90.5% | 91.6% |

The third version raises the central value by 5%, but P(value < price) edges up from 90.5% to 91.6%:
anchoring revenue on SEMI's market forecasts gives a narrower right tail than the second version's
judgement-based revenue regimes (whose super-cycle went up to €125bn). Grounding the assumptions in
outside data made the model more defensible, not more optimistic.

## 8. Limitations

- **Distributions are judgement calls.** In particular, the regime weights (20% / 55% / 25%), the WFE
  ranges after 2028 and the end of the high-growth period are not observable. The dashboard lets every
  parameter be changed.
- **The cost of capital is decisive and hard to pin down.** Every half point of WACC is worth roughly
  €110–140 per share. The CAPM gives ASML a β above 1; the market seems to price it as a lower-risk
  monopoly.
- **Near-term profits are slightly conservative**: NOPAT per share is about 11% below the 2027 consensus
  EPS (see section 2).
- **Long-run returns.** A 40% RONIC in perpetuity is an assumption about how long the EUV monopoly lasts;
  the exit-multiple cross-check shows how much this matters.
- **No explicit cycle.** One level per driver over the whole horizon smooths the semiconductor cycle.
- **Capital returns.** Buybacks at a price above intrinsic value would transfer value from remaining to
  selling shareholders; the model ignores this, as well as future share-based dilution.
- **Mixed dates.** The balance sheet is at 31 December 2025, the guidance at July 2026, the share price at
  2 October 2026 and the peer multiples at 12 October 2026. Peers close their fiscal years in June (Lam,
  KLA) and October (Applied Materials), so "next fiscal year" is close to, but not exactly, calendar 2027.

## 9. Conclusion

**91.6% of simulated scenarios give an intrinsic value below the €1,653 share price** (84.7% with an
exit-multiple terminal value), and the central value is €1,274. Multiples tell a different story: ASML
trades at 31.7x its 2027 consensus EPS, in line with Applied Materials, Lam Research and KLA, and analysts'
median target, discounted back one year, is €1,752. The share is fairly priced *relative to its sector*;
the question this analysis raises is whether the sector as a whole is priced for an AI investment cycle
that lasts longer, or is discounted at a lower rate, than sourced assumptions support.

---

**Sources.** ASML, *Annual Report 2025* (US GAAP): consolidated statements of operations, balance sheet and
cash flows (pages 276–281), notes 2, 14 and 16, CFO letter (page 52); ASML Q2 2026 results press release
(15 July 2026); SEMI equipment market forecasts (WFE 2024–2028); Euronext Amsterdam share price (via
stockanalysis.com); peer multiples, analyst consensus and price targets (S&P Global via stockanalysis.com
and Yahoo Finance, 12–13 October 2026); 10-year Bund yield (Investing.com, 29 September 2026); EUR/USD (ECB
reference rates, September 2026); β (Intrinio); implied equity risk premium (A. Damodaran, January 2026).

**Reproducibility.** `python scripts/run_asml.py` and `streamlit run Investment_project_NPV.py`
("ASML valuation" page).
