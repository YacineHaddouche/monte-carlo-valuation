# ASML: how likely is the share to be worth less than its price?

*Three-stage DCF valuation with Monte Carlo simulation, cross-checked against peer multiples and analyst
targets · financials from the 2025 Annual Report (US GAAP) and the Q3 2026 results, share price at
15 October 2026*

## 1. Question and short answer

ASML is the sole supplier of EUV lithography systems, the machines needed to print the most advanced
chips. In 2025 it reported €32.7bn of sales (+15.6%), a 52.8% gross margin and €9.6bn of net income. On
14 October 2026 it reported record third-quarter sales of €11.7bn at a 57.5% gross margin, guided 2026 to
€44–45bn at a gross margin of about 56%, and said its planned supply for 2027 and 2028 would not fully meet
customer demand. The share nevertheless fell 4.2% the next day and closed at €1,464.20 on 15 October 2026,
11% below its 2 October close. That is a market capitalisation of about €561bn, or 36 times our estimate
of 2026 operating profit after tax (NOPAT).

A single-scenario DCF hides how much this price depends on a few assumptions. We therefore simulate
1,000,000 scenarios in which ten value drivers move at the same time, each following a justified
probability distribution. The question is: **what is the probability that the intrinsic value per share
is below the share price?**

**Answer: 59.5%** (standard error 0.05 point). The central scenario gives €1,428 per share, the median
€1,388, and 40.5% of scenarios exceed the share price. With an exit-multiple terminal value the probability
falls to 45.3%. **The share price now sits near the centre of the DCF distribution.**

Two things moved at once. The Q3 results raised our central value by 12% (from €1,274 to €1,428), mainly
through lower operating costs, a lower risk-free rate and a weaker euro. Over the same two weeks the share
price fell 11%. At 25.7x its 2027 consensus EPS, ASML now trades **below its peers** (median 29.3x). The
reverse DCF shows the price needs only slightly more than our central assumptions: €77bn of revenue in 2030
(central: €74.6bn), or a WACC of 8.36% (central: 8.50%).

## 2. Model

**Scope.** Nominal-euro DCF. Year 0 is 31 December 2025, the date of the latest annual balance sheet and
the latest disclosed share count. The model has three stages:

1. **2026–2030, explicit forecast.** Revenue is €44.5bn in 2026 (midpoint of the updated guidance) and
   €57.2bn in 2027 (analyst consensus after the Q3 results), then grows at a constant rate up to the
   simulated 2030 level. The gross margin moves from 56% and the R&D + SG&A ratio from 13.9% (both 2026,
   see below) to their simulated 2030 levels.
2. **From 2031, high-growth period.** Revenue grows at the simulated 2031 rate, which fades linearly to the
   perpetual growth rate by a **simulated end year** (between 2036 and 2050), then stays at the perpetual
   rate. Margins stay at their 2030 level. Explicit cash flows run to 2050.
3. **Terminal value at the end of 2050**, by the value-driver formula:

   TV = NOPAT₂₀₅₁ × (1 − g / RONIC) / (WACC − g)

   Growing at g requires reinvesting g / RONIC of profits each year, where RONIC is the return on new
   invested capital. ASML earned about 106% on its invested capital in 2025 (NOPAT of €9.3bn on €8.8bn),
   flattered by customer prepayments. In perpetuity we assume 40%: still far above the cost of capital
   (the EUV monopoly), but well below today's level.

**2026 from the Q3 results.** Nine months of accounts plus the fourth-quarter guidance pin 2026 down:

| | First nine months 2026 | Q4 2026 guidance | Full year 2026 (model) |
| --- | --- | --- | --- |
| Total net sales | €29.76bn | €14.2–15.2bn | €44.5bn |
| Gross margin | 55.0% | about 57% | 56% |
| R&D + SG&A | €4.59bn (15.4% of sales) | about €1.6bn | €6.19bn, 13.9% of sales |

**Revenue 2030 is built from the market ASML sells into.**

Revenue 2030 (€) = WFE market 2030 ($) × ASML revenue per $ of WFE ÷ EUR/USD

WFE (wafer fab equipment) is what chipmakers spend on fab tools. Splitting revenue this way separates two
questions: how much the industry will invest (the AI cycle), and how much of each dollar goes to
lithography (the technology: EUV layers, High-NA). Each part can be checked against an outside source:
SEMI's market forecasts on one side, ASML's history on the other.

| | 2024 | 2025 | 2026 |
| --- | --- | --- | --- |
| WFE market (SEMI) | $104.3bn | $116.9bn | $143.9bn (forecast) |
| ASML total net sales | €28.3bn | €32.7bn | €44.5bn (guidance) |
| EUR/USD (average) | 1.08 | 1.13 | 1.15 |
| **ASML revenue per $ of WFE** | **29%** | **32%** | **36%** |

The 2030 dollar figure is converted at the spot rate of 15 October 2026 (1.12 $ per €).

**Cash flows, for each year.**

- **EBIT** = sales × (gross margin − R&D and SG&A ratio). R&D and SG&A already include depreciation.
- **Tax** at 17%, the 2026 effective-rate guidance (16.7% over the first nine months). NOPAT = EBIT − tax.
- **FCF** = NOPAT + D&A − capex − investment in working capital, with:
  - D&A at 3.5% of sales (3.1% in 2025, 2.6% over nine months of 2026);
  - capex (property, plant, equipment and intangibles) at 5.0% of sales (4.2% over nine months of 2026,
    5.0% in 2025);
  - working capital at 10% of each additional euro of sales. This is conservative for now: customer
    prepayments (non-current contract liabilities up from €3.4bn to €9.3bn in nine months) funded the
    2026 growth.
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
- Roll the result forward to the share-price date: grow it at the cost of capital for 288 days, then
  subtract the €6.18 of dividends per share paid in between (€1.60 + €2.70 + €1.88). The next €1.88
  interim dividend is payable on 4 November 2026, after the price date.

Starting from the December 2025 balance sheet keeps the bridge consistent: the 2026 cash flows are all in
the DCF, and the €6.1bn of 2026 buybacks only exchange cash for shares. A September 2026 base would need the
September share count, which ASML does not publish in its quarterly statements.

**Consistency with reported figures and with the consensus.** The central scenario gives a 2026 operating
margin of 42.1%, against 39.6% over the first nine months and 44.4% in Q3, and a 2026 FCF of €13.7bn. Its
NOPAT per share is €40.3 in 2026 and €53.1 in 2027, against consensus EPS of €40.82 and €55.54. The 4% gap
in 2027 is about what interest income and buybacks add to EPS: **the model is now in line with the
consensus on near-term profits.**

## 3. Uncertain drivers and distributions

| Driver | Distribution | Parameters | Rationale |
| --- | --- | --- | --- |
| WFE market 2030 | Mixture of three PERTs | Downturn 15%: $150 / 175 / 200bn · Base 55%: $195 / 220 / 245bn · AI super-cycle 30%: $240 / 265 / 300bn | SEMI expects $143.9bn in 2026, then +21.8% in 2027 and +14.1% in 2028, about $200bn in 2028. Downturn: AI capex digestion and tighter export controls on China (WFE has fallen 15–25% from peak to trough in past cycles). Base: growth slows to about 5% a year after 2028. Super-cycle: about 15% a year continues. Weights moved from 20% / 55% / 25% after the Q3 results: demand exceeds ASML's planned supply in 2027 and 2028, and some customers want to order for 2029 and 2030. |
| ASML revenue per $ of WFE | PERT | 33% / 38% / 42% | 29% → 32% → 36% from 2024 to 2026: more EUV layers per wafer, High-NA systems at about twice the price of low-NA EUV, a growing installed base. Downside: a memory-heavy or China-heavy mix (China can only buy DUV). |
| Gross margin 2030 | PERT | 54% / 59% / 62% | Company target for 2030: 56–60%. 52.8% in 2025, about 56% in 2026, 57.5% in Q3 2026. A downturn would pull it back below the 2026 level. |
| R&D + SG&A / sales (mature) | Normal | mean 13%, SD 1.5% | 18.2% in 2025, 13.9% in 2026 as sales jump 36%. Costs keep growing more slowly than sales, but R&D for High-NA and Hyper-NA keeps the ratio from falling much further. (15% before the Q3 results, which would have meant costs growing faster than sales from 2026.) |
| Revenue growth in 2031 (fading) | PERT | 0% / 8% / 14% | Semiconductor equipment is cyclical: a flat period after the AI build-out is possible. |
| End of the high-growth period | PERT | 2036 / 2042 / 2050 | How long the technology lead keeps ASML growing faster than the economy. 2036: High-NA is the last generation and competitors (Chinese EUV programmes, nanoimprint) catch up. 2042: one more generation, Hyper-NA (numerical aperture 0.75, in research), carries the lead about a dozen years past 2030. 2050: Hyper-NA plus AI-driven compute demand keep chips growing faster than GDP for two decades. |
| Perpetual growth | PERT | 1.5% / 2.5% / 3.5% | About inflation (2%) plus a share of real growth in chip demand. |
| Risk-free rate | Normal | mean 3.4%, SD 0.25% | 10-year Bund yield: 3.38% on 15 October 2026 (3.62% on 29 September). |
| β | PERT | 1.0 / 1.2 / 1.45 | From 1.15 (1-year raw) to 1.43 (5-year, Blume-adjusted), as published by Intrinio. |
| Equity risk premium | PERT | 3.75% / 4.25% / 5.5% | Mode at the implied premium of 4.23% (Damodaran, January 2026); 5.5% at the top of the range used by practitioners. |

The resulting revenue 2030 has a central value of €74.6bn ($220bn × 38% ÷ 1.12), in line with the few
available analyst estimates for 2030 (about €74.5bn), and a P5–P95 range of €57–96bn. The WACC has a
central value of 8.50% and a P5–P95 range of 7.8–9.7%. The high-growth period ends between 2038 and 2047
in 90% of the scenarios.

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
| Value, central scenario (modes and means) | €1,428 |
| Mean value per share (SE) | €1,424 (€0.32) |
| Standard deviation | €316 |
| P5 / P50 / P95 | €970 / €1,388 / €1,996 |
| **P(value < share price of €1,464)** | **59.5%** (SE 0.05 pt) |

**Within each WFE market regime** (each simulated on its own, the other drivers unchanged):

| Regime | Probability | Mean revenue 2030 | Mean value per share | P(value < price) |
| --- | --- | --- | --- | --- |
| Downturn | 15% | €59.1bn | €1,133 | 93.6% |
| Base | 55% | €74.3bn | €1,382 | 66.9% |
| AI super-cycle | 30% | €90.1bn | €1,639 | 30.4% |

**Reading the results.**

1. **The share price is close to the centre of the distribution.** It sits just above the median
   (€1,388) and the central scenario (€1,428). The price is consistent with our base regime plus slightly
   favourable drivers; a super-cycle would make the share cheap, a downturn expensive.
2. **Terminal value no longer dominates.** With explicit flows to 2050, it accounts for 28% of the central
   Enterprise Value (€507bn). The value-driver formula implies about 15x next-year NOPAT (P5–P95:
   12.8x–18.3x), a mature-company multiple reached only in 2051.
3. **The correlation barely changes the answer.** A positive WFE–margin correlation widens the spread (SD
   €303 → €323 from ρ = 0 to ρ = +0.8), but P(value < price) only moves from 60.1% to 59.2%.
4. **The new regime weights matter little.** With the old weights (20% / 55% / 25%), the mean would be
   €1,398 and P(value < price) 62.6%, instead of €1,424 and 59.5%.

**Terminal-value cross-check.** Replacing the value-driver formula with an exit multiple of 20x next-year
NOPAT gives a central value of €1,538, a mean of €1,535 and **P(value < price) = 45.3%**.

## 5. Cross-check: what do multiples and analysts say?

A DCF says what a company is worth given explicit assumptions. Multiples say what the market pays for
comparable companies. Putting them side by side shows whether a gap comes from ASML or from the sector.

**Peer multiples** (15 October 2026 close):

| | Forward P/E | Trailing P/E | EV / EBIT |
| --- | --- | --- | --- |
| Applied Materials | 24.4x | 37.1x | 35.2x |
| Lam Research | 29.3x | 48.2x | 42.2x |
| KLA | 32.1x | 47.7x | 40.4x |
| **Peer median** | **29.3x** | **47.7x** | **40.4x** |
| ASML | 25.7x | 41.0x | 35.6x |

Forward P/E = share price / next fiscal year's consensus EPS. ASML now trades **below its peers** on all
three multiples, even though it is the only monopoly of the group. Two weeks earlier, at the 12 October
close, it traded in line with them (31.7x against a median of 32.7x): its share price fell while its 2027
consensus EPS rose from €52.22 to €55.54.

![Football field](../results/asml_football_field.png)

| Method | Low | Central | High |
| --- | --- | --- | --- |
| DCF Monte Carlo, value-driver terminal value (P5 / P50 / P95) | €970 | €1,388 | €1,996 |
| DCF Monte Carlo, exit-multiple terminal value (P5 / P50 / P95) | €1,056 | €1,502 | €2,127 |
| Peer forward P/E × 2027 consensus EPS of €55.54 (lowest / median / highest peer) | €1,356 | €1,626 | €1,782 |
| Analyst price targets, in € and discounted back one year (low / median / high, 41 analysts) | €715 | €1,899 | €2,377 |

**Reading the football field.** The share price falls inside every range. It sits near the centre of
the two DCFs, at the bottom of the peer range, and well below the analysts' median target. On this
evidence, the market is not paying more for ASML than sourced assumptions justify; if anything, relative
to its peers and to analysts, it is paying less.

## 6. Sensitivities: what does the market assume?

**Tornado chart.** Each driver moves from its P5 to its P95, the others staying at their central value:

| Driver | Driver P5 → P95 | Value per share | Swing |
| --- | --- | --- | --- |
| WFE market 2030 | $170bn → $278bn | €1,143 → €1,762 | €619 |
| Revenue growth 2031 (fading) | 3.2% → 11.9% | €1,172 → €1,682 | €510 |
| β | 1.07 → 1.35 | €1,576 → €1,284 | €292 |
| Equity risk premium | 3.9% → 4.9% | €1,537 → €1,247 | €291 |
| Risk-free rate | 3.0% → 3.8% | €1,537 → €1,332 | €205 |
| ASML revenue per $ of WFE | 35.0% → 40.6% | €1,327 → €1,512 | €185 |
| End of the high-growth period | 2038 → 2047 | €1,347 → €1,524 | €177 |
| Perpetual growth | 1.9% → 3.1% | €1,348 → €1,525 | €177 |
| R&D + SG&A / sales | 10.5% → 15.5% | €1,500 → €1,355 | €145 |
| Gross margin 2030 | 56.1% → 61.0% | €1,342 → €1,486 | €144 |

The **size of the 2030 market** dominates, followed by growth after 2030 and by the three components of the
cost of capital.

**Reverse DCF.** We solve for the value of each driver that exactly justifies the €1,464 share price, with
the others at their central value (`scipy.optimize.brentq`):

- **2030 revenue of €77bn** (central: €74.6bn), i.e. a WFE market of about $227bn at a 38% share;
- or **8.6% revenue growth in 2031**, fading to the perpetual rate by 2042 (central: 8%);
- or **growth above the perpetual rate until 2043** (central: 2042);
- or a **WACC of 8.36%** (central: 8.50%), i.e. a β of about 1.17 with our risk-free rate and premium.

Each of these sits within a few percent of our central value. Before the Q3 results, at the 2 October
price, the same exercise required €97bn of revenue in 2030, high growth until 2065 or a 7.3% WACC.

## 7. How the model evolved

A model that disagrees with the market in 99% of its scenarios is more likely to be too narrow than the
market is to be wrong. The model was revised three times. Each change below has its own justification;
none was chosen to reach the share price.

| Step | Value per share | Change |
| --- | --- | --- |
| First version: 10-year DCF, Gordon growth on the 2035 FCF, WACC 9.0% | €1,068 | |
| Fade period extended to 2040 (three-stage DCF) | €1,158 | +€90 |
| Terminal value by the value-driver formula (RONIC 40%) | €1,150 | −€7 |
| Second version: WACC built from Rf + β × ERP (8.7%) | €1,210 | +€60 |
| Mid-year discounting | €1,260 | +€51 |
| 2027 revenue at the analyst consensus (€54.7bn) | €1,267 | +€7 |
| High-growth period to 2042 (simulated end year, mode) | €1,309 | +€42 |
| Third version: revenue 2030 from WFE × ASML share (€72.7bn) | €1,274 | −€36 |
| Q3 2026: roll-forward to 15 October 2026 | €1,278 | +€4 |
| Q3 2026: 2026 guidance (€44.5bn, gross margin 56%, R&D + SG&A 13.9%) | €1,289 | +€11 |
| Q3 2026: 2027 consensus (€57.2bn) | €1,293 | +€4 |
| Q3 2026: R&D + SG&A at scale 13% (was 15%) | €1,348 | +€55 |
| Q3 2026: Bund at 3.4% (WACC 8.50%) | €1,395 | +€47 |
| Q3 2026: EUR/USD at 1.12 (revenue 2030 in €) | €1,428 | +€33 |

| | First version | Second version | Third version | Current model |
| --- | --- | --- | --- | --- |
| Date | 5 October 2026 | 7 October 2026 | 13 October 2026 | 16 October 2026 |
| Share price used | €1,653 | €1,653 | €1,653 | €1,464 |
| Value, central scenario | €1,068 | €1,210 | €1,274 | €1,428 |
| Mean value per share | €1,083 | €1,210 | €1,247 | €1,424 |
| P5 / P95 | €795 / €1,440 | €766 / €1,796 | €848 / €1,752 | €970 / €1,996 |
| P(value < price) | 99.1% | 90.5% | 91.6% | 59.5% |

Of the €154 rise since the third version, €99 comes from data (the roll-forward, the 2026 guidance, the
2027 consensus, the Bund yield and the exchange rate) and €55 from a judgement that the new data forced: a
15% mature cost ratio no longer made sense once 2026 came in at 13.9%.

P(value < price) fell from 91.6% to 59.5% for two reasons of similar size. Measured against the old
€1,653 price, the current model gives 78.5%: the Q3 update accounts for 13 points. The fall in the share
price to €1,464 accounts for the other 19.

## 8. Limitations

- **Distributions are judgement calls.** In particular, the regime weights (15% / 55% / 30%), the WFE
  ranges after 2028, the mature cost ratio and the end of the high-growth period are not observable. The
  dashboard lets every parameter be changed.
- **The cost of capital is decisive and hard to pin down.** Every half point of WACC is worth roughly
  €120–150 per share. β comes from a data provider, not from our own regression.
- **The exchange rate only affects revenue.** A weaker euro raises 2030 revenue in euros; the model keeps
  margins unchanged, although most of ASML's costs are in euros, so the effect on profits is understated.
- **Working capital.** 10% of additional sales is conservative while customers prepay for 2027–2028
  systems.
- **Long-run returns.** A 40% RONIC in perpetuity is an assumption about how long the EUV monopoly lasts;
  the exit-multiple cross-check shows how much this matters.
- **No explicit cycle.** One level per driver over the whole horizon smooths the semiconductor cycle.
- **Supply limits.** ASML expects demand above its planned capacity in 2027 and 2028: revenue in those
  years is capped by output, which the consensus already reflects.
- **Capital returns.** Buybacks at a price above intrinsic value would transfer value from remaining to
  selling shareholders; the model ignores this, as well as future share-based dilution.
- **Book values.** Non-operating assets are at their December 2025 book value; the Q3 2026 revaluation of
  equity investments (a €0.5bn gain, about €1.3 per share) is left out.
- **Peer fiscal years.** Peers close their fiscal years in June (Lam, KLA) and October (Applied Materials),
  so "next fiscal year" is close to, but not exactly, calendar 2027.

## 9. Conclusion

**59.5% of simulated scenarios give an intrinsic value below the €1,464 share price** (45.3% with an
exit-multiple terminal value), and the central value is €1,428. After the Q3 2026 results and the fall in
the share price, the DCF, the peer multiples and the analysts' targets all bracket the price. ASML looks
**fairly valued on fundamentals and cheap relative to its peers**. The price needs only our base case with
slightly favourable drivers; what it does not price in is the AI super-cycle, which would make the share
worth about €1,640.

---

**Sources.** ASML, *Annual Report 2025* (US GAAP): consolidated statements of operations, balance sheet and
cash flows (pages 276–281), notes 2, 14 and 16, CFO letter (page 52); ASML Q2 2026 results press release
(15 July 2026); ASML Q3 2026 results press release and US GAAP financial statements (14 October 2026); SEMI
equipment market forecasts (WFE 2024–2028); Euronext Amsterdam share price (Yahoo Finance, MarketScreener);
peer multiples, analyst consensus and price targets (S&P Global via stockanalysis.com and Yahoo Finance,
16 October 2026); 10-year Bund yield (Trading Economics, 15 October 2026); EUR/USD (ECB reference rate,
15 October 2026); β (Intrinio); implied equity risk premium (A. Damodaran, January 2026).

**Reproducibility.** `python scripts/run_asml.py` and `streamlit run Investment_project_NPV.py`
("ASML valuation" page).
