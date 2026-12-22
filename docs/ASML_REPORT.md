# ASML: what is a share worth?

*DCF with Monte Carlo simulation, cross-checked against six peers. Financials from the 2025 Annual Report (US GAAP) and
the Q3 2026 results. Market data at the close of 21 December 2026.*

The two-page version is the [investment memo](ASML_MEMO.pdf). The live model is in
[Excel](../excel/asml_dcf_model.xlsx).

## 1. Short answer

ASML is the only supplier of EUV lithography systems, the machines needed to print the most advanced chips. Its share closed
at €1,295.40 on 21 December 2026, hours before the US Congress passed the MATCH Act, which would restrict its sales to China.

| Case | Value per share | Against the price | P(value < price) |
| --- | --- | --- | --- |
| No new export controls | €1,461 | +13% | 32.5% |
| 10% of sales lost, costs shrink with sales | €1,322 | +2% | 50.5% |
| 10% of sales lost, costs do not shrink | €1,283 | −1% | 56.1% |

**The price already assumes that the controls bite.** It equals our central value with 9.3% of sales lost for good from 2027.
If the controls are blocked or softened, the share is about 13% too cheap. Peers point the other way: ASML trades 25–31% above
their median multiples. We conclude that the share is **fairly valued, with more upside than downside on the China question
alone.**

## 2. Model

**Scope.** Nominal-euro DCF in three stages. Year 0 is 31 December 2025, the latest annual balance sheet.

1. **2026–2030, explicit forecast.** Revenue is €44.5bn in 2026 (midpoint of the guidance) and €57.2bn in 2027 (analyst
   consensus), then grows at a constant rate to its simulated 2030 level. Gross margin and the R&D + SG&A ratio move from
   their 2026 to their 2030 levels.
2. **From 2031, high-growth period.** Growth fades in a straight line to the perpetual rate by a simulated year between 2036
   and 2050. Margins stay flat. Cash flows are explicit to 2050.
3. **Terminal value in 2050**, by the value-driver formula:

   TV = NOPAT₂₀₅₁ × (1 − g / RONIC) / (WACC − g)

   Growing at g requires reinvesting g / RONIC of profits, where RONIC is the return on new invested capital. ASML earned
   about 106% on invested capital in 2025, flattered by customer prepayments. In perpetuity we assume 40%.

**Revenue 2030 is built from the market ASML sells into:**

Revenue 2030 (€) = wafer fab equipment (WFE) market ($) × ASML revenue per $ of WFE ÷ EUR/USD

This separates how much chipmakers will invest from how much of each dollar goes to lithography. Each part can be checked
against an outside source.

| | 2024 | 2025 | 2026 |
| --- | --- | --- | --- |
| WFE market (SEMI) | $104.3bn | $116.9bn | $143.9bn (forecast) |
| ASML total net sales | €28.3bn | €32.7bn | €44.5bn (guidance) |
| EUR/USD (average) | 1.08 | 1.13 | 1.15 |
| **ASML revenue per $ of WFE** | **29%** | **32%** | **36%** |

**Cash flows.** EBIT = sales × (gross margin − R&D and SG&A ratio). Tax is 17% (2026 guidance). FCF = NOPAT + D&A (3.5% of
sales) − capex (5.0% of sales) − working capital (10% of additional sales).

**Discounting.** Cash arrives throughout the year, so flows are discounted at mid-year. An exit multiple is different: it is a
price paid on 31 December 2050, so it is discounted over the full 25 years. The WACC is the CAPM cost of equity, because debt
is under 1% of ASML's value.

**From enterprise value to value per share.** Add net cash (€8.68bn) and non-operating assets at book value (€2.14bn: Carl Zeiss
SMT and equity investments), divide by 385.4m shares, grow the result at the cost of capital to 21 December 2026, and subtract
the €8.06 of dividends paid in between.

## 3. Uncertain drivers

| Driver | Distribution | Parameters | Rationale |
| --- | --- | --- | --- |
| WFE market 2030 | Mixture of three PERTs | Downturn 15%: $150 / 175 / 200bn · Base 55%: $195 / 220 / 245bn · AI super-cycle 30%: $240 / 265 / 300bn | SEMI expects about $200bn in 2028. Downturn: AI capex digestion (WFE has fallen 15–25% from peak to trough before). Base: growth of about 5% a year after 2028. Super-cycle: about 15% a year. |
| ASML revenue per $ of WFE | PERT | 33% / 38% / 42% | 29% → 36% from 2024 to 2026: more EUV layers, High-NA systems. Downside: a memory-heavy mix. |
| Gross margin 2030 | PERT | 54% / 59% / 62% | Company target: 56–60%. About 56% in 2026. |
| R&D + SG&A / sales | Normal | mean 13%, SD 1.5% | 18.2% in 2025, 13.9% in 2026 as sales jump 36%. |
| Revenue growth in 2031 | PERT | 0% / 8% / 14% | A flat period after the AI build-out is possible. |
| End of the high-growth period | PERT | 2036 / 2042 / 2050 | 2036: High-NA is the last generation. 2042: Hyper-NA carries the lead further. 2050: two decades of AI-driven demand. |
| Perpetual growth | PERT | 1.5% / 2.5% / 3.5% | About inflation plus part of real growth. |
| Risk-free rate | Normal | mean 3.2%, SD 0.25% | 10-year Bund: 3.21% on 21 December 2026. |
| β | PERT | 1.15 / 1.29 / 1.43 | From the 1-year raw estimate to the 5-year Blume-adjusted one. The mode is the midpoint. |
| Equity risk premium | PERT | 3.75% / 4.25% / 5.5% | Implied premium of 4.23% (Damodaran, January 2026). |

The central WACC is 8.68% (P5–P95: 8.0–9.8%), and central 2030 revenue is €78.1bn (P5–P95: €60–100bn). One draw applies to the
whole horizon: the model captures uncertainty about the level of each driver, not year-to-year cycles.

The WFE market and the gross margin are linked through a Gaussian copula with **ρ = +0.5**, because ASML's own targets pair low
revenue with low margin (€44bn ↔ 56%) and high revenue with high margin (€60bn ↔ 60%). The other drivers are independent.

## 4. Results (1,000,000 iterations, seed 42)

![Value-per-share distribution and tornado chart](../results/asml_valuation.png)

Without new export controls, the mean is €1,461 (standard deviation €315), the median €1,427 and the P5–P95 range
€1,004–2,031.

| WFE regime | Probability | Mean revenue 2030 | Mean value per share | P(value < price) |
| --- | --- | --- | --- | --- |
| Downturn | 15% | €61.9bn | €1,162 | 77.0% |
| Base | 55% | €77.8bn | €1,418 | 33.6% |
| AI super-cycle | 30% | €94.3bn | €1,683 | 7.2% |

- **The size of the 2030 market matters most.** Moving it from its P5 to its P95 changes the value by €634. Growth in 2031 comes
  next (€519), then the equity risk premium (€308).
- **Terminal value is 27% of enterprise value**, because cash flows are explicit to 2050. The formula implies about 15x
  next-year NOPAT.
- **The correlation barely matters.** P(value < price) moves from 32.0% to 32.8% when ρ goes from 0 to +0.8.
- **Exit-multiple cross-check.** At 20x next-year NOPAT, the central value is €1,565 and P(value < price) is 21.2%.

## 5. Stress test: export controls on China

The MATCH Act would require licences, normally denied, to sell immersion DUV machines to China or to service them. Congress passed
it on 21 December 2026 and it awaits the President's signature. Allies would have 150 days to adopt matching rules before US
rules reach equipment made in their countries. ASML expects China to be about 20% of 2026 sales, and analysts estimate that
about half is exposed, hence a loss of 10% of sales.

This is an event, not a market forecast, so it stays outside the simulated drivers.

| Sales lost from 2027 | Value, costs do not shrink | Value, costs shrink with sales |
| --- | --- | --- |
| 0% | €1,461 | €1,461 |
| 5% | €1,372 | €1,392 |
| 10% | €1,283 | €1,322 |
| 15% | €1,194 | €1,253 |
| 20% | €1,105 | €1,183 |

If the only question were whether 10% of sales is lost, the price would imply a 93% probability of it. Two things could make the
loss smaller: ASML expects demand to exceed its supply in 2027 and 2028, so machines refused to China could go elsewhere, and
it still plans to raise DUV immersion capacity by 30% in 2027. One could make it larger: losing the service business on
machines already installed in China.

## 6. Peers and analysts

![Football field](../results/asml_football_field.png)

Every multiple uses the 21 December close and consensus for **calendar 2027**. Fiscal years are converted: a company closing in
June has half of each fiscal year in 2027.

| | EV / EBITDA | EV / EBIT | P/E |
| --- | --- | --- | --- |
| Applied Materials | 13.0x | 13.6x | 15.9x |
| Lam Research | 14.1x | 14.5x | 17.5x |
| KLA | 19.1x | 20.0x | 23.6x |
| Tokyo Electron | 12.2x | 13.5x | 17.8x |
| ASM International | 12.7x | 14.4x | 18.2x |
| BE Semiconductor (Besi) | 17.0x | 18.3x | 22.3x |
| **Peer median** | **13.6x** | **14.5x** | **18.0x** |
| **ASML** | **17.8x** | **18.8x** | **22.5x** |
| ASML premium | +31% | +30% | +25% |

At the median multiples, ASML would be worth about €1,000–1,040. A premium is defensible for the only EUV supplier, but it means the
relative valuation gives no support to a "cheap" verdict. KLA, with a similar operating margin, trades slightly higher.

**This reverses our October conclusion** that ASML was cheaper than its peers. Three things changed: the sector fell sharply, the peer
group grew from three companies to six, and fiscal years are now aligned.

Analyst targets (€717 / €1,839 / €2,455 for the low, median and high, discounted one year) were collected before the vote and are
probably stale.

## 7. What does the price assume?

Without new controls, and changing one driver at a time, the €1,295 price is justified by any of these:

- 2030 revenue of **€68bn** (central: €78.1bn);
- **5.1%** growth in 2031 (central: 8%);
- growth back to the perpetual rate by **2034** (central: 2042);
- a WACC of **9.44%** (central: 8.68%).

## 8. Track record

**The October forecast.** On 16 October 2026 this model gave a 59.5% probability that the share was worth less than its €1,464
price: slightly expensive. By 21 December the share had lost 11.5%. With the October assumptions left untouched and only the date
rolled forward, the median is €1,408 and the new price sits at the 35% mark of the distribution, well inside the P5–P95 range
(€984–2,024). The direction was right, but two months and one price prove little about a long-term valuation, and the model did
not have export controls as a separate risk. That is why section 5 exists.

**What changed since October.** The operating assumptions and scenario weights are frozen. The changes are two method corrections and
observable market data.

| Step | Value per share | Change |
| --- | --- | --- |
| Fourth version, 16 October 2026 | €1,428 | |
| β at 1.29, the middle of its published range (was 1.20) | €1,339 | −€89 |
| Roll-forward to 21 December 2026 | €1,358 | +€19 |
| Bund at 3.2% (was 3.4%) | €1,403 | +€45 |
| EUR/USD at 1.07 (was 1.12) | €1,461 | +€58 |

The second correction, discounting the exit multiple at year-end, only affects the cross-check. At the October data it lowers that
value from €1,538 to €1,518.

**Earlier versions.** The first three compare with the 2 October price of €1,653.

| | First | Second | Third | Fourth | Current |
| --- | --- | --- | --- | --- | --- |
| Date | 5 October | 7 October | 13 October | 16 October | 22 December |
| Central value | €1,068 | €1,210 | €1,274 | €1,428 | €1,461 |
| P(value < price) | 99.1% | 90.5% | 91.6% | 59.5% | 32.5% |

The first version was a 10-year DCF. The second extended the fade and rebuilt the terminal value and the WACC. The third built
revenue from the WFE market. The fourth added the Q3 2026 results. Every step is in `results/asml_model_bridge.csv`.

## 9. Limitations

- **The exchange rate helps more than it should.** The model converts a dollar market into euros, so a weaker euro adds €58 per share.
  ASML invoices mostly in euros, so part of this gain may never appear. At 1.12, the value would be €1,403 without controls
  and €1,233 with them.
- **Revenue may be too cautious after 2027.** The December consensus is €70.8bn for 2028, against €63.5bn here.
- **Distributions are judgement calls**, above all the regime weights and the end of the high-growth period. The dashboard lets every
  parameter be changed.
- **The cost of capital is hard to pin down.** Half a point of WACC is worth €113–134 per share. β comes from data
  providers, not from our own regression.
- **Peer consensus has mixed dates**, from 11 November (Tokyo Electron) to 20 December 2026. Prices are all from 21 December.
- **Customer prepayments are not treated as debt.** Each €1bn reclassified as debt would remove about €2.8 per share.
- **No explicit cycle.** One level per driver smooths the semiconductor cycle.
- **Share count.** The year-end 2025 count is used, since the 2026 buybacks are not deducted from cash either.

## 10. Conclusion

At €1,295 the market already pays for a permanent loss of about 9% of sales. **Fairly valued**: the DCF offers 13% upside if the controls do
not bite and almost none if they do, while peers do not support a higher price. Below about €1,050 the share would also be priced
for a market downturn on top of the controls. Above about €1,460, it would need better than our central case even without them.

---

**Sources.** ASML, *Annual Report 2025* (US GAAP), pages 276–281, notes 2, 14 and 16, CFO letter (page 52); ASML Q2 and
[Q3 2026 results](https://www.sec.gov/Archives/edgar/data/0000937966/000162828026065813/pressreleasefinancialresul.htm);
SEMI equipment market forecasts; MATCH Act: [StockAnalysis](https://stockanalysis.com/news/asml-warns-match-act-chip-shortages/) and
[NL Times](https://nltimes.nl/2026/12/22/us-congress-passes-match-act-microchip-regulations-will-impact-asml), 22 December 2026;
closing prices of 21 December 2026 (Euronext, Nasdaq, Tokyo Stock Exchange); consensus: MarketScreener (dates in
`comparables.py`); analyst targets: S&P Global via stockanalysis.com; 10-year Bund: 3.21% (dpa-AFX, 21 December 2026);
EUR/USD: ECB reference rate; β: Intrinio; equity risk premium: A. Damodaran, January 2026.

**Reproducibility.** `python scripts/run_asml.py`, `python scripts/build_excel_model.py`, and
`streamlit run Investment_project_NPV.py`.

*An analytical exercise based on public information and stated assumptions. Not investment advice.*
