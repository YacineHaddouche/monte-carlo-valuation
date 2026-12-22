"""Builds excel/asml_dcf_model.xlsx: the ASML DCF as a live Excel model.

Run from the project root:  python scripts/build_excel_model.py  (needs openpyxl, see requirements-dev.txt)
The inputs come from the Python assumptions, so both implementations always start from the same numbers. Everything
else in the workbook is an Excel formula. Open and save the file once in Excel (or LibreOffice) to calculate it.
"""

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference, Series
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation

from mc_valuation.asml.assumptions import (
    ASML_INPUTS,
    ASML_MARKET,
    ASML_OPERATIONS,
    EXPORT_CONTROL_REVENUE_LOSS,
)
from mc_valuation.asml.comparables import ANALYST_TARGETS_USD, ASML_CONSENSUS, ASML_REVENUE_CONSENSUS, PEERS
from mc_valuation.asml.simulation import central_values, export_control_scenarios, value_scenarios

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "excel" / "asml_dcf_model.xlsx"

NAVY, PALE, YELLOW, GREY = "1F3864", "D9E1F2", "FFF2CC", "595959"
BLACK, BLUE, GREEN = "000000", "0000FF", "008000"
EURO, EURO_M, PCT, PCT2, MULT = ('"€"#,##0;("€"#,##0);"-"', '#,##0;(#,##0);"-"', '0.0%;(0.0%);"-"',
                                 '0.00%;(0.00%);"-"', '0.0"x"')
THIN = Side(style="thin", color="BFBFBF")

workbook = Workbook()
workbook.remove(workbook.active)


def put(sheet, address, value, fmt=None, color=BLACK, bold=False, fill=None, italic=False, size=10, align=None,
        wrap=False):
    cell = sheet[address]
    cell.value = value
    cell.font = Font(name="Arial", size=size, bold=bold, italic=italic, color=color)
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = PatternFill("solid", fgColor=fill)
    if color == GREY and cell.column > 2:  # notes sit next to numbers: leave a small gap
        cell.alignment = Alignment(horizontal="left", indent=1)
    if align or wrap:
        cell.alignment = Alignment(horizontal=align, vertical="top" if wrap else None, wrap_text=wrap)
    return cell


def new_sheet(name, title, subtitle, widths):
    sheet = workbook.create_sheet(name)
    sheet.sheet_view.showGridLines = False
    sheet.sheet_view.zoomScale = 90
    for letter, width in widths.items():
        sheet.column_dimensions[letter].width = width
    put(sheet, "B1", title, bold=True, size=14)
    put(sheet, "B2", subtitle, color=GREY)
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight = 1, 0
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    return sheet


def band(sheet, row, text, last_column, first_column=2):
    for k in range(first_column, last_column + 1):
        sheet.cell(row, k).fill = PatternFill("solid", fgColor=NAVY)
    put(sheet, f"{col(first_column)}{row}", text, color="FFFFFF", bold=True, fill=NAVY)


def header(sheet, row, labels, first_column=2):
    for k, label in enumerate(labels):
        cell = put(sheet, f"{col(first_column + k)}{row}", label, bold=True, fill=PALE)
        text_column = label in ("How to read it", "Rationale", "Reading", "Status")
        cell.alignment = Alignment(horizontal=None if k == 0 else "left" if text_column else "right", vertical="bottom",
                                   indent=1 if text_column else 0, wrap_text=k > 0)


def rule(sheet, row, first_column, last_column):
    for k in range(first_column, last_column + 1):
        sheet.cell(row, k).border = Border(top=THIN)


# ------------------------------------------------------------------------------------------------- Inputs
inputs = new_sheet("Inputs", "Inputs", "Blue = hard-coded input, black = formula, green = link to another sheet, "
                   "yellow = switch. Amounts in € million unless stated.",
                   {"A": 2, "B": 70, "C": 13, "D": 11, "E": 11, "F": 11, "G": 100})
center = central_values()
names: dict[str, str] = {}  # key → absolute reference


def input_row(row, key, label, value, fmt, source="", color=BLUE, fill=None):
    put(inputs, f"B{row}", label)
    put(inputs, f"C{row}", value, fmt, color=color, fill=fill)
    put(inputs, f"G{row}", source, color=GREY)
    names[key] = f"Inputs!$C${row}"


band(inputs, 4, "1. Switches", 7)
input_row(5, "regime", "WFE market regime (1 = downturn, 2 = base, 3 = AI super-cycle)", 2, "0",
          "Base is the most likely regime (55%). Changes the 2030 market size only.", fill=YELLOW)
input_row(6, "controls", "China export controls (0 = no, 1 = yes)", 0, "0",
          "US MATCH Act: passed by Congress on 21 December 2026, awaiting the President's signature.", fill=YELLOW)
input_row(7, "costs_adjust", "If controls apply, do R&D and SG&A shrink with sales? (0 = no, 1 = yes)", 0, "0",
          "0 is the cautious case: the same costs in euros weigh on fewer sales.", fill=YELLOW)
input_row(8, "method", "Terminal value (1 = perpetuity, 2 = exit multiple)", 1, "0",
          "1 = NOPAT × (1 − g / RONIC) / (WACC − g). 2 = multiple of next-year NOPAT, used as a cross-check.", fill=YELLOW)
for address, choices in (("C5", "1,2,3"), ("C6", "0,1"), ("C7", "0,1"), ("C8", "1,2")):
    validation = DataValidation(type="list", formula1=f'"{choices}"', allow_blank=False, showErrorMessage=True)
    inputs.add_data_validation(validation)
    validation.add(address)

band(inputs, 10, "2. Market data at the 21 December 2026 close", 7)
input_row(11, "price", "Share price (€)", ASML_MARKET.share_price, '"€"#,##0.00', "Euronext Amsterdam, close on 21 December 2026.")
input_row(12, "shares", "Shares outstanding (million)", ASML_MARKET.shares_outstanding / 1e6, "#,##0.0",
          "Annual Report 2025, balance sheet at 31 December 2025.")
input_row(13, "fx", "EUR/USD ($ per €)", ASML_MARKET.eur_usd, "0.00", "ECB reference rate, 1.0707 on 21 December 2026.")
input_row(14, "days", "Days from 31 December 2025 to the share-price date", 355, "0", "31 December 2025 to 21 December 2026.")
input_row(15, "dividends", "Dividends paid since 31 December 2025 (€ per share)", ASML_MARKET.dividends_paid_since, '"€"0.00',
          "€1.60 (February) + €2.70 (May) + €1.88 (August) + €1.88 (4 November 2026).")

band(inputs, 17, "3. Net cash and other assets at 31 December 2025", 7)
input_row(18, "cash", "Cash and short-term investments", ASML_MARKET.cash / 1e6, EURO_M, "Annual Report 2025: €12,916.0m + €405.9m.")
input_row(19, "debt", "Borrowings", ASML_MARKET.debt / 1e6, EURO_M, "Annual Report 2025: €1,681.9m short-term + €2,709.0m long-term.")
input_row(20, "leases", "Lease liabilities", ASML_MARKET.lease_liabilities / 1e6, EURO_M, "Annual Report 2025, note 14.")
input_row(21, "other_assets", "Non-operating assets", ASML_MARKET.non_operating_assets / 1e6, EURO_M,
          "Annual Report 2025: Carl Zeiss SMT €822.6m + equity investments €1,320.7m, at book value.")

band(inputs, 23, "4. Revenue 2030 = WFE market × ASML revenue per $ of WFE ÷ EUR/USD", 7)
header(inputs, 24, ["WFE market in 2030 ($bn)", "Mode", "Minimum", "Maximum", "Probability", "Rationale"])
notes = ("AI capex digestion and tighter export controls. WFE fell 15–25% from peak to trough in past cycles.",
         "SEMI expects about $200bn in 2028, then growth slows to about 5% a year.",
         "Growth of about 15% a year continues after 2028.")
mixture = ASML_INPUTS.wfe_2030
for k, (name, weight, pert, note) in enumerate(zip(mixture.names, mixture.weights, mixture.components, notes)):
    row = 25 + k
    put(inputs, f"B{row}", f"{k + 1}. {name}")
    for letter, value in zip("CDE", (pert.mode, pert.minimum, pert.maximum)):
        put(inputs, f"{letter}{row}", value / 1e9, "#,##0", color=BLUE)
    put(inputs, f"F{row}", weight, "0%", color=BLUE)
    put(inputs, f"G{row}", note, color=GREY)
input_row(28, "wfe", "WFE market used ($bn)", "=INDEX(C25:C27,C5)", "#,##0", "Regime chosen in section 1.", color=BLACK)
input_row(29, "share", "ASML revenue per $ of WFE", center["asml_wfe_share"], PCT,
          "29% in 2024, 32% in 2025, 36% in 2026: more EUV layers and High-NA systems. Range 33–42%.")

band(inputs, 31, "5. Operating assumptions (frozen at 16 October 2026)", 7)
ops = ASML_OPERATIONS
rows = [
    ("rev25", "Revenue 2025", ops.revenue_last_year / 1e6, EURO_M, "Annual Report 2025."),
    ("rev26", "Revenue 2026", ops.revenue_first_year / 1e6, EURO_M, "Midpoint of the €44–45bn guidance (Q3 2026 results)."),
    ("rev27", "Revenue 2027", ops.revenue_second_year / 1e6, EURO_M, "Analyst consensus after the Q3 2026 results. The December consensus is €57.6bn."),
    ("gm26", "Gross margin 2026", ops.gross_margin_first_year, PCT, "Guidance: around 56%."),
    ("gm30", "Gross margin from 2030", center["gross_margin_2030"], PCT, "Company target for 2030: 56–60%. Range 54–62%."),
    ("opex26", "R&D + SG&A / sales 2026", ops.opex_ratio_first_year, PCT, "€4.59bn over nine months + about €1.6bn guided for Q4."),
    ("opex30", "R&D + SG&A / sales from 2030", center["opex_ratio"], PCT, "18.2% in 2025, 13.9% in 2026. Mean 13%, standard deviation 1.5%."),
    ("g31", "Revenue growth in 2031", center["growth_2031"], PCT, "Fades in a straight line to perpetual growth. Range 0–14%."),
    ("end", "Year when growth reaches the perpetual rate", center["growth_end_year"], "0", "High-NA, then Hyper-NA. Range 2036–2050."),
    ("g", "Perpetual growth", center["terminal_growth"], PCT, "About inflation (2%) plus part of real growth. Range 1.5–3.5%."),
    ("ronic", "Return on new capital in perpetuity (RONIC)", ops.terminal_ronic, PCT, "About 106% in 2025. 40% is well above the cost of capital, well below today."),
    ("tax", "Tax rate", ops.tax_rate, PCT, "2026 guidance; 16.7% over nine months."),
    ("da", "D&A / sales", ops.depreciation_rate, PCT, "3.1% in 2025, 2.6% over nine months of 2026."),
    ("capex", "Capex / sales", ops.capex_rate, PCT, "5.0% in 2025, 4.2% over nine months of 2026."),
    ("nwc", "Working capital / additional sales", ops.working_capital_rate, PCT, "Assumption. Cautious while customers prepay."),
    ("multiple", "Exit multiple (EV / next-year NOPAT)", ops.exit_multiple, MULT, "Cross-check only: mature semiconductor-equipment level."),
    ("loss_base", "Sales lost if export controls apply", EXPORT_CONTROL_REVENUE_LOSS, PCT,
     "China is about 20% of 2026 sales and analysts estimate that about half is exposed. Applied from 2027."),
]
for k, (key, label, value, fmt, source) in enumerate(rows):
    input_row(32 + k, key, label, value, fmt, source)
row = 32 + len(rows)
input_row(row, "loss", "Sales lost used", f'=C6*{names["loss_base"].split("!")[1]}', PCT, color=BLACK)

band(inputs, row + 2, "6. Cost of capital", 7)
input_row(row + 3, "rf", "Risk-free rate", center["risk_free"], PCT2, "10-year Bund: 3.21% on 21 December 2026.")
input_row(row + 4, "beta", "Beta", center["beta"], "0.00", "Midpoint of published estimates: 1.15 (1-year raw) to 1.43 (5-year, Blume-adjusted).")
input_row(row + 5, "erp", "Equity risk premium", center["equity_premium"], PCT2, "Implied premium of 4.23% (A. Damodaran, January 2026). Range 3.75–5.5%.")
inputs.freeze_panes = "C4"

# --------------------------------------------------------------------------------------------------- WACC
wacc = new_sheet("WACC", "Cost of capital", "Cost of equity by the CAPM. ASML has more cash than debt, so the WACC equals the cost of equity.",
                 {"A": 2, "B": 46, "C": 15, "D": 80})
band(wacc, 4, "Build-up", 4)
for r_, label, formula, fmt, note in (
    (5, "Risk-free rate", f"={names['rf']}", PCT2, ""),
    (6, "Beta", f"={names['beta']}", "0.00", ""),
    (7, "Equity risk premium", f"={names['erp']}", PCT2, ""),
    (8, "Cost of equity = WACC", "=C5+C6*C7", PCT2, "Risk-free rate + beta × equity risk premium"),
):
    put(wacc, f"B{r_}", label, bold=r_ == 8)
    put(wacc, f"C{r_}", formula, fmt, color=BLACK if r_ == 8 else GREEN, bold=r_ == 8)
    put(wacc, f"D{r_}", note, color=GREY)
rule(wacc, 8, 2, 3)
band(wacc, 11, "Is it right to ignore debt?", 4)
put(wacc, "B12", "Market capitalisation (€m)"); put(wacc, "C12", f"={names['price']}*{names['shares']}", EURO_M, color=GREEN)
put(wacc, "B13", "Borrowings and leases (€m)"); put(wacc, "C13", f"={names['debt']}+{names['leases']}", EURO_M, color=GREEN)
put(wacc, "B14", "Debt / (debt + equity)", bold=True); put(wacc, "C14", "=C13/(C12+C13)", PCT, bold=True)
put(wacc, "D14", "Below 1%: adding the cost of debt would move the WACC by a few basis points at most.", color=GREY)
names["wacc"] = "WACC!$C$8"

# ----------------------------------------------------------------------------------------------- Forecast
YEARS = list(range(2025, 2051))
FIRST = 3  # column C = 2025
forecast = new_sheet("Forecast", "Forecast and free cash flow", "€ million. 2025 actual, 2026 guidance, 2027 consensus, "
                     "2030 from the WFE market, then growth fades to the perpetual rate.",
                     {"A": 2, "B": 40, **{col(FIRST + k): 11 for k in range(len(YEARS))}})
last = FIRST + len(YEARS) - 1
band(forecast, 4, "Income statement and free cash flow", last)
put(forecast, "B5", "Year to 31 December", bold=True, fill=PALE)
for k, year in enumerate(YEARS):
    put(forecast, f"{col(FIRST + k)}5", year, '0"A"' if year == 2025 else '0"E"', bold=True, fill=PALE, align="right")
labels = {6: "Fade weight (1 = full 2031 growth)", 7: "Revenue growth", 8: "Revenue", 9: "Gross margin", 10: "Gross profit",
          11: "R&D + SG&A / sales", 12: "R&D + SG&A", 13: "EBIT", 14: "EBIT margin", 15: "Tax", 16: "NOPAT", 17: "D&A",
          18: "Capex", 19: "Increase in working capital", 20: "Free cash flow", 21: "EBITDA",
          22: "Ramp from 2026 to 2030", 23: "Year number", 24: "Discount factor (mid-year)", 25: "Present value of free cash flow"}
bold_rows = (8, 13, 16, 20, 25)
for r_, label in labels.items():
    put(forecast, f"B{r_}", label, bold=r_ in bold_rows)
target = f"{names['wfe']}*1000*{names['share']}/{names['fx']}*(1-{names['loss']})"
rev27 = f"{names['rev27']}*(1-{names['loss']})"
opex30 = f"{names['opex30']}/IF({names['costs_adjust']}=1,1,1-{names['loss']})"
for k, year in enumerate(YEARS):
    c, p_ = col(FIRST + k), col(FIRST + k - 1)
    formats = {6: "0.00", 22: "0.00", 7: PCT, 9: PCT, 11: PCT, 14: PCT, 24: "0.000", 23: "0"}
    f: dict[int, object] = {}
    if year == 2025:
        f[8] = f"={names['rev25']}"
        f[9], f[13] = 0.528, 11_301  # Annual Report 2025
        f[10], f[12], f[11], f[14] = f"={c}8*{c}9", f"={c}10-{c}13", f"={c}12/{c}8", f"={c}13/{c}8"
    else:
        if year == 2026:
            f[8] = f"={names['rev26']}"
        elif year == 2027:
            f[8] = f"={rev27}"
        elif year <= 2030:
            f[8] = f"=$E$8*(({target})/$E$8)^(({c}$5-$E$5)/($H$5-$E$5))"
        else:
            f[6] = f"=MAX(0,MIN(1,1-({c}$5-$I$5)/({names['end']}-$H$5)))"
            f[8] = f"={p_}8*(1+{names['g']}+({names['g31']}-{names['g']})*{c}6)"
        f[7] = f"={c}8/{p_}8-1"
        f[22] = f"=MIN(1,({c}$5-$D$5)/($H$5-$D$5))"
        ramp = f"{c}22"
        f[9] = f"={names['gm26']}+({names['gm30']}-{names['gm26']})*{ramp}"
        f[10] = f"={c}8*{c}9"
        f[11] = f"={names['opex26']}+({opex30}-{names['opex26']})*{ramp}"
        f[12] = f"={c}8*{c}11"
        f[13], f[14] = f"={c}10-{c}12", f"={c}13/{c}8"
        f[15] = f"=MAX(0,{c}13)*{names['tax']}"
        f[16] = f"={c}13-{c}15"
        f[17], f[18] = f"={c}8*{names['da']}", f"={c}8*{names['capex']}"
        f[19] = f"=({c}8-{p_}8)*{names['nwc']}"
        f[20] = f"={c}16+{c}17-{c}18-{c}19"
        f[21] = f"={c}13+{c}17"
        f[23] = f"={c}$5-$C$5"
        f[24] = f"=1/(1+{names['wacc']})^({c}23-0.5)"
        f[25] = f"={c}20*{c}24"
    for r_, value in f.items():
        linked = isinstance(value, str) and value.count("!") == 1 and value.startswith("=Inputs!") and value[1:].count("*") == 0 and "+" not in value
        color = BLUE if not isinstance(value, str) else GREEN if linked else BLACK
        put(forecast, f"{c}{r_}", value, formats.get(r_, EURO_M), color=color, bold=r_ in bold_rows)
for r_ in (13, 16, 20, 25):
    rule(forecast, r_, 2, last)
forecast["C9"].comment = Comment("ASML Annual Report 2025: gross margin 52.8%, income from operations €11,301m.", "Model")
put(forecast, "B27", "Check: revenue against the December 2026 analyst consensus", bold=True)
put(forecast, "B28", "Consensus revenue (MarketScreener, 18 December 2026)")
put(forecast, "B29", "Model / consensus − 1")
for year, value in ASML_REVENUE_CONSENSUS.items():
    c = col(FIRST + year - 2025)
    put(forecast, f"{c}28", value / 1e6, EURO_M, color=BLUE)
    put(forecast, f"{c}29", f"={c}8/{c}28-1", PCT)
forecast.freeze_panes = "C6"
L = col(last)

# ---------------------------------------------------------------------------------------------------- DCF
dcf = new_sheet("DCF", "From free cash flow to value per share", "€ million unless stated. Both terminal values are always computed; the switch on "
                "the Inputs sheet picks the headline.", {"A": 2, "B": 52, "C": 18, "D": 18, "E": 96})
header(dcf, 4, ["", "Perpetuity", "Exit multiple", ""])
lines = {
    5: ("Sum of discounted free cash flows, 2026–2050", f"=SUM(Forecast!D25:{L}25)", "=C5", EURO_M, "Cash flows arrive through the year: mid-year discounting."),
    6: ("NOPAT 2051", f"=Forecast!{L}16*(1+{names['g']})", "=C6", EURO_M, "NOPAT 2050 × (1 + g)"),
    7: ("Multiple of next-year NOPAT", f"=(1-{names['g']}/{names['ronic']})/({names['wacc']}-{names['g']})", f"={names['multiple']}", MULT,
        "Perpetuity: (1 − g / RONIC) / (WACC − g)"),
    8: ("Terminal value at the end of 2050", "=C6*C7", "=D6*D7", EURO_M, ""),
    9: ("Discount factor", f"=1/(1+{names['wacc']})^24.5", f"=1/(1+{names['wacc']})^25", "0.000",
        "A perpetuity values mid-year flows (24.5 years). An exit multiple is a price paid at year-end (25 years)."),
    10: ("Present value of the terminal value", "=C8*C9", "=D8*D9", EURO_M, ""),
    11: ("Enterprise value at 31 December 2025", "=C5+C10", "=D5+D10", EURO_M, ""),
    12: ("Terminal value / enterprise value", "=C10/C11", "=D10/D11", PCT, ""),
    14: ("Cash and short-term investments", f"={names['cash']}", "=C14", EURO_M, ""),
    15: ("Borrowings", f"=-{names['debt']}", "=C15", EURO_M, ""),
    16: ("Lease liabilities", f"=-{names['leases']}", "=C16", EURO_M, ""),
    17: ("Non-operating assets", f"={names['other_assets']}", "=C17", EURO_M, ""),
    18: ("Equity value at 31 December 2025", "=C11+SUM(C14:C17)", "=D11+SUM(D14:D17)", EURO_M, ""),
    20: ("Shares outstanding (million)", f"={names['shares']}", "=C20", "#,##0.0", ""),
    21: ("Value per share at 31 December 2025 (€)", "=C18/C20", "=D18/D20", EURO, ""),
    22: ("Roll-forward to the share-price date (€)", f"=C21*((1+{names['wacc']})^({names['days']}/365)-1)",
         f"=D21*((1+{names['wacc']})^({names['days']}/365)-1)", EURO, "Grown at the cost of capital, so that value and price are compared on the same day."),
    23: ("Dividends paid since (€)", f"=-{names['dividends']}", "=C23", '"€"0.00;("€"0.00)', ""),
    24: ("Value per share (€)", "=C21+C22+C23", "=D21+D22+D23", EURO, ""),
    26: ("Share price (€)", f"={names['price']}", "=C26", EURO, ""),
    27: ("Upside / (downside)", "=C24/C26-1", "=D24/D26-1", PCT, ""),
}
strong = (11, 18, 24, 27)
for r_, (label, c_value, d_value, fmt, note) in lines.items():
    put(dcf, f"B{r_}", label, bold=r_ in strong)
    for letter, value in (("C", c_value), ("D", d_value)):
        link = value.startswith("=Inputs!") or value.startswith("=-Inputs!")
        put(dcf, f"{letter}{r_}", value, fmt, color=GREEN if link and value.count("!") == 1 else BLACK, bold=r_ in strong)
    put(dcf, f"E{r_}", note, color=GREY)
for r_ in strong:
    rule(dcf, r_, 2, 4)
put(dcf, "B29", "Headline value per share (€)", bold=True, fill=PALE)
put(dcf, "C29", f"=IF({names['method']}=1,C24,D24)", EURO, bold=True, fill=PALE)
put(dcf, "E29", "Terminal value chosen on the Inputs sheet.", color=GREY)
band(dcf, 31, "What the DCF implies in market multiples", 5)
for r_, label, row_, fmt in ((32, "Implied EV / EBITDA 2027", 21, MULT), (33, "Implied EV / EBIT 2027", 13, MULT)):
    put(dcf, f"B{r_}", label)
    for letter in "CD":
        put(dcf, f"{letter}{r_}", f"={letter}11/Forecast!$E${row_}", fmt)
put(dcf, "E32", "Compare with ASML's market multiples and its peers on the Comps sheet.", color=GREY)

# -------------------------------------------------------------------------------------------------- Comps
comps = new_sheet("Comps", "Trading multiples, calendar 2027", "Consensus by fiscal year is converted to calendar 2027, and every price is the "
                  "21 December 2026 close. Millions of local currency.",
                  {"A": 2, "B": 30, **{col(k): 14 for k in range(3, 24)}})
band(comps, 4, "1. Source data", 15)
header(comps, 5, ["Company", "Currency", "Fiscal year ends in month", "Price, 21 Dec 2026", "Source price", "Source market cap", "Source EV",
                  "EBITDA, FY ending 2027", "EBITDA, next FY", "EBIT, FY ending 2027", "EBIT, next FY", "EPS, FY ending 2027", "EPS, next FY", "Source page date"])
comps.column_dimensions["O"].width = 20
companies = (*PEERS, ASML_CONSENSUS)
first_row = 6
for k, company in enumerate(companies):
    r_ = first_row + k
    values = [company.name, company.currency, company.fiscal_year_end_month, company.price, company.reference_price,
              company.reference_market_cap, company.reference_enterprise_value, *company.ebitda, *company.ebit, *company.eps, company.page_date]
    fmts = [None, None, "0", "#,##0.00", "#,##0.00", "#,##0", "#,##0", *["#,##0"] * 4, *["#,##0.00"] * 2, None]
    for j, (value, fmt) in enumerate(zip(values, fmts)):
        put(comps, f"{col(2 + j)}{r_}", value, fmt, color=BLACK if j == 0 else BLUE, bold=company is ASML_CONSENSUS and j == 0,
            align="right" if j in (1, 13) else None)
put(comps, "B14", "Source: MarketScreener consensus pages (date in the last column); closing prices from Euronext, Nasdaq and the Tokyo Stock Exchange. "
    "KLA's EPS is consensus net income ÷ 1.303bn shares, and its 'source price' is the 21 December close.", color=GREY)
band(comps, 16, "2. Calendar-2027 multiples", 13)
header(comps, 17, ["Company", "Weight of FY ending 2027", "Market cap", "Net debt / (cash)", "Enterprise value", "EBITDA 2027", "EBIT 2027",
                   "EPS 2027", "EV / EBITDA", "EV / EBIT", "P/E", "EBIT / EBITDA"])
second = 18
for k, company in enumerate(companies):
    s_, r_ = first_row + k, second + k + (1 if company is ASML_CONSENSUS else 0)
    bold = company is ASML_CONSENSUS
    formulas = [f"=B{s_}", f"=D{s_}/12", f"=G{s_}*E{s_}/F{s_}", f"=H{s_}-G{s_}", f"=D{r_}+E{r_}",
                f"=C{r_}*I{s_}+(1-C{r_})*J{s_}", f"=C{r_}*K{s_}+(1-C{r_})*L{s_}", f"=C{r_}*M{s_}+(1-C{r_})*N{s_}",
                f"=F{r_}/G{r_}", f"=F{r_}/H{r_}", f"=E{s_}/I{r_}", f"=H{r_}/G{r_}"]
    fmts = [None, "0%", EURO_M, EURO_M, EURO_M, "#,##0", "#,##0", "#,##0.00", MULT, MULT, MULT, "0%"]
    for j, (formula, fmt) in enumerate(zip(formulas, fmts)):
        put(comps, f"{col(2 + j)}{r_}", formula, fmt, bold=bold)
median, asml_row = second + len(PEERS), second + len(PEERS) + 1
put(comps, f"B{median}", "Peer median", bold=True, fill=PALE)
for letter in "CDEFGHI":
    comps[f"{letter}{median}"].fill = PatternFill("solid", fgColor=PALE)
for letter in "JKL":
    put(comps, f"{letter}{median}", f"=MEDIAN({letter}{second}:{letter}{median - 1})", MULT, bold=True, fill=PALE)
put(comps, f"B{asml_row + 1}", "ASML premium / (discount) to the median")
for letter in "JKL":
    put(comps, f"{letter}{asml_row + 1}", f"={letter}{asml_row}/{letter}{median}-1", PCT)
band(comps, 28, "3. ASML value per share at peer multiples (€)", 6)
header(comps, 29, ["Multiple", "Lowest peer", "Median", "Highest peer", "ASML metric 2027"])
shares_ = f"(G{first_row + len(PEERS)}/F{first_row + len(PEERS)})"
for r_, label, letter, metric in ((30, "EV / EBITDA", "J", "G"), (31, "EV / EBIT", "K", "H"), (32, "P/E", "L", "I")):
    put(comps, f"B{r_}", label)
    put(comps, f"F{r_}", f"={metric}{asml_row}", "#,##0.00" if metric == "I" else "#,##0")
    for out, function in zip("CDE", ("MIN", "MEDIAN", "MAX")):
        multiple = f"{function}({letter}{second}:{letter}{median - 1})"
        formula = f"={multiple}*$F{r_}" if metric == "I" else f"=({multiple}*$F{r_}-$E${asml_row})/{shares_}"
        put(comps, f"{out}{r_}", formula, EURO)
comps.row_dimensions[5].height = comps.row_dimensions[17].height = 40
comps.freeze_panes = "C4"

# -------------------------------------------------------------------------- Sensitivity and its scenarios
sens = new_sheet("Sensitivity", "Sensitivity tables", "Value per share in €, live. Red = below the share price, blue = above. "
                 "Blue axis values can be changed; black ones follow the inputs.",
                 {"A": 2, "B": 34, **{col(k): 13 for k in range(3, 12)}})
engine = new_sheet("Scenarios", "Scenarios behind the sensitivity tables", "One row = one cell of the Sensitivity sheet. Each row recomputes the "
                   "whole DCF with ordinary formulas (no macro, no data table), so it also works in Google Sheets and Numbers.",
                   {"A": 2, "B": 8, **{col(k): 11 for k in range(3, 40)}})
PARAMETERS = ("wacc", "g", "wfe", "share", "loss", "multiple")
engine_header = ["Table", "WACC", "Growth", "WFE ($bn)", "ASML share", "Sales lost", "Exit multiple", "R&D + SG&A 2030"]
header(engine, 4, engine_header)
REV = 11  # column K = revenue 2025
for k, year in enumerate(YEARS):
    put(engine, f"{col(REV + k)}4", year, "0", bold=True, fill=PALE, align="right")
put(engine, f"{col(REV)}3", "Revenue (€ million)", color=GREY)
OUT = REV + len(YEARS) + 1
for k, label in enumerate(("PV of cash flows", "Terminal value, perpetuity", "Terminal value, multiple", "Value, perpetuity (€)", "Value, multiple (€)")):
    put(engine, f"{col(OUT + k)}4", label, bold=True, fill=PALE, align="right", wrap=True)
    engine.column_dimensions[col(OUT + k)].width = 15
engine.row_dimensions[4].height = 40
engine.freeze_panes = "C5"
engine_row = 5


def scenario(table: int, **changes: str) -> int:
    """Adds one scenario row; `changes` maps a parameter to the cell that holds its tested value."""
    global engine_row
    r_ = engine_row
    engine_row += 1
    put(engine, f"B{r_}", table, "0")
    for k, (key, fmt) in enumerate(zip(PARAMETERS, (PCT2, PCT2, "#,##0", PCT, PCT, MULT))):
        put(engine, f"{col(3 + k)}{r_}", f"={changes.get(key, names[key])}", fmt, color=GREEN)
    put(engine, f"I{r_}", f"={names['opex30']}/IF({names['costs_adjust']}=1,1,1-G{r_})", PCT)
    first, final = col(REV), col(REV + len(YEARS) - 1)
    for k, year in enumerate(YEARS):
        c, p_ = col(REV + k), col(REV + k - 1)
        source = col(FIRST + k)
        if year == 2025:
            formula = f"={names['rev25']}"
        elif year == 2026:
            formula = f"={names['rev26']}"
        elif year == 2027:
            formula = f"={names['rev27']}*(1-$G{r_})"
        elif year <= 2030:
            base = f"${col(REV + 2)}{r_}"
            formula = f"={base}*(($E{r_}*1000*$F{r_}/{names['fx']}*(1-$G{r_}))/{base})^(({c}$4-${col(REV + 2)}$4)/3)"
        else:
            formula = f"={p_}{r_}*(1+$D{r_}+({names['g31']}-$D{r_})*Forecast!{source}$6)"
        put(engine, f"{c}{r_}", formula, "#,##0", color=GREEN if year <= 2026 else BLACK)
    now, before = f"${col(REV + 1)}{r_}:${final}{r_}", f"${first}{r_}:${col(REV + len(YEARS) - 2)}{r_}"
    line = {n: f"Forecast!$D${n}:${L}${n}" for n in (9, 22, 23)}
    margin = f"({line[9]}-{names['opex26']}-(I{r_}-{names['opex26']})*{line[22]})*(1-{names['tax']})"
    flow = f"{now}*({margin}+{names['da']}-{names['capex']}-{names['nwc']})+{before}*{names['nwc']}"
    put(engine, f"{col(OUT)}{r_}", f"=SUMPRODUCT(({flow})/(1+C{r_})^({line[23]}-0.5))", "#,##0")
    nopat = f"${final}{r_}*(Forecast!${L}$9-I{r_})*(1-{names['tax']})*(1+D{r_})"
    put(engine, f"{col(OUT + 1)}{r_}", f"={nopat}*(1-D{r_}/{names['ronic']})/(C{r_}-D{r_})/(1+C{r_})^24.5", "#,##0")
    put(engine, f"{col(OUT + 2)}{r_}", f"={nopat}*H{r_}/(1+C{r_})^25", "#,##0")
    for k in (0, 1):
        put(engine, f"{col(OUT + 3 + k)}{r_}", f"=({col(OUT)}{r_}+{col(OUT + 1 + k)}{r_}+SUM(DCF!$C$14:$C$17))/{names['shares']}"
            f"*(1+C{r_})^({names['days']}/365)-{names['dividends']}", EURO, bold=True)
    return r_


def sensitivity_table(number, top, title, row_label, column_label, row_key, column_key, row_values, column_values, row_fmt, column_fmt,
                      method=1, note=""):
    """Two-way table: `row_key` varies across the top, `column_key` down the side."""
    band(sens, top, title, 7)
    put(sens, f"B{top + 1}", f"Down: {column_label}. Across: {row_label}.", color=GREY)
    corner = top + 2
    sens[f"B{corner}"].fill = PatternFill("solid", fgColor=PALE)
    for j, value in enumerate(row_values):
        put(sens, f"{col(3 + j)}{corner}", value, row_fmt, bold=True, fill=PALE, color=BLACK if isinstance(value, str) else BLUE)
    for i, value in enumerate(column_values):
        row_ = corner + 1 + i
        put(sens, f"B{row_}", value, column_fmt, bold=True, fill=PALE, color=BLACK if isinstance(value, str) else BLUE, align="right")
        for j in range(len(row_values)):
            down = f"Sensitivity!$B${row_}"
            if column_key == "regime":
                down = f"INDEX(Inputs!$C$25:$C$27,Sensitivity!$B${row_})"
            r_ = scenario(number, **{row_key: f"Sensitivity!${col(3 + j)}${corner}", ("wfe" if column_key == "regime" else column_key): down})
            put(sens, f"{col(3 + j)}{row_}", f"=Scenarios!{col(OUT + 2 + method)}{r_}", EURO, color=GREEN)
    reference = f"C{corner + 1}:{col(2 + len(row_values))}{corner + len(column_values)}"
    for test, color in ((f"C{corner + 1}<{names['price']}", "FCE4E4"), (f"C{corner + 1}>={names['price']}", "E3F0FC")):
        sens.conditional_formatting.add(reference, FormulaRule(formula=[test], fill=PatternFill("solid", bgColor=color)))
    if note:
        put(sens, f"B{corner + 1 + len(column_values)}", note, color=GREY)
    return corner


STEPS = ("-0.01", "-0.005", "", "+0.005", "+0.01")
wacc_axis = [f"={names['wacc']}{d}" for d in STEPS]
T1 = sensitivity_table(1, 4, "1. WACC and perpetual growth", "perpetual growth", "WACC", "g", "wacc",
                       [f"={names['g']}{d}" for d in STEPS], wacc_axis, PCT, PCT2)
T2 = sensitivity_table(2, 14, "2. Size of the market and ASML's share of it", "ASML revenue per $ of WFE", "WFE market 2030 ($bn)", "share", "wfe",
                       [0.34, 0.36, 0.38, 0.40, 0.42], [175, 200, 220, 245, 265], PCT, "#,##0")
T3 = sensitivity_table(3, 24, "3. Export controls and market regime", "sales lost to export controls from 2027",
                       "WFE regime (1 = downturn, 2 = base, 3 = super-cycle)", "loss", "regime", [0.0, 0.05, 0.10, 0.15, 0.20], [1, 2, 3], "0%", "0",
                       note="R&D and SG&A follow the costs switch on the Inputs sheet (default: they do not shrink).")
T4 = sensitivity_table(4, 33, "4. Exit multiple and WACC (exit-multiple terminal value)", "exit multiple (EV / next-year NOPAT)", "WACC", "multiple", "wacc",
                       [16, 18, 20, 22, 24], wacc_axis, MULT, PCT2, method=2)

# ----------------------------------------------------------------------------------------- Football field
field = new_sheet("Football field", "Football field", "Value per share in €. Monte Carlo ranges are pasted from Python; everything else is live.",
                  {"A": 2, "B": 40, "C": 12, "D": 12, "E": 12, "F": 12, "G": 12, "H": 60})
header(field, 4, ["Method", "Low", "Central", "High", "High − low", "Price", "Reading"])
python = pd.read_csv(ROOT / "results" / "asml_football_field.csv", index_col=0)
static = "Python, 1,000,000 scenarios: P5 / P50 / P95"
rows_ = [(name, *(float(python.loc[name, c]) for c in ("Low", "Central", "High")), static) for name in python.index[:3]]
rows_ += [(name, f"=Comps!C{r_}", f"=Comps!D{r_}", f"=Comps!E{r_}", "Lowest / median / highest of six peers")
          for name, r_ in zip(python.index[3:6], (30, 31, 32))]
targets = [f"={ANALYST_TARGETS_USD[k]}/{names['fx']}/(1+{names['wacc']})" for k in ("Low", "Median", "High")]
rows_.append((python.index[6], *targets, "Low / median / high of 41 analysts, before the vote on export controls"))
for k, (name, low, central, high, reading) in enumerate(rows_):
    r_ = 5 + k
    put(field, f"B{r_}", name)
    for letter, value in zip("CDE", (low, central, high)):
        color = BLUE if not isinstance(value, str) else GREEN if "Comps" in value else BLACK
        put(field, f"{letter}{r_}", value, EURO, color=color)
    put(field, f"F{r_}", f"=E{r_}-C{r_}", EURO)
    put(field, f"G{r_}", f"={names['price']}", EURO, color=GREEN)
    put(field, f"H{r_}", reading, color=GREY)
field["C11"].comment = Comment("Analyst targets in $: stockanalysis.com (S&P Global), page read on 12 December 2026. Converted to € and discounted one year.", "Model")
chart = BarChart()
chart.type, chart.grouping, chart.overlap, chart.gapWidth = "bar", "stacked", 100, 60
categories = Reference(field, min_col=2, min_row=5, max_row=11)
invisible = Series(Reference(field, min_col=3, min_row=5, max_row=11), title="Low")
invisible.graphicalProperties.noFill = True
invisible.graphicalProperties.line.noFill = True
visible = Series(Reference(field, min_col=6, min_row=5, max_row=11), title="Low to high")
visible.graphicalProperties.solidFill = "2A78D6"
chart.series = [invisible, visible]
chart.set_categories(categories)
chart.legend = None
chart.title = "ASML value per share by method, low to high (€)"
chart.title.overlay = False
chart.roundedCorners = False
chart.x_axis.delete = chart.y_axis.delete = False
chart.x_axis.scaling.orientation = "maxMin"
chart.y_axis.scaling.min, chart.y_axis.scaling.max = 500, 2_600
chart.y_axis.number_format, chart.y_axis.majorGridlines = '"€"#,##0', chart.y_axis.majorGridlines
chart.height, chart.width = 9.5, 24
field.add_chart(chart, "B14")

# ------------------------------------------------------------------------------------------------- Checks
checks = new_sheet("Checks", "Checks", "The same case computed twice: live in this workbook and in Python (src/mc_valuation/asml).",
                   {"A": 2, "B": 58, "C": 16, "D": 16, "E": 14, "F": 26})
header(checks, 4, ["Value per share (€)", "Excel", "Python", "Gap", "Status"])
from dataclasses import replace  # noqa: E402  (only needed here)

exit_operations = replace(ASML_OPERATIONS, terminal_method="exit_multiple")
python_checks = [
    ("Perpetuity terminal value, WACC and growth at their central values", f"=Sensitivity!E{T1 + 3}", float(value_scenarios(center))),
    ("Exit-multiple terminal value, 20x", f"=Sensitivity!E{T4 + 3}", float(value_scenarios(center, exit_operations))),
    ("Export controls: 10% of sales lost, costs do not adjust", f"=Sensitivity!E{T3 + 2}", float(export_control_scenarios(center))),
    ("WACC + 1 point, growth + 1 point", f"=Sensitivity!G{T1 + 5}",
     float(value_scenarios({**center, "wacc": center["risk_free"] + center["beta"] * center["equity_premium"] + 0.01,
                            "terminal_growth": center["terminal_growth"] + 0.01}))),
    ("WFE market $265bn, ASML share 42%", f"=Sensitivity!G{T2 + 5}", float(value_scenarios({**center, "wfe_2030": 265e9, "asml_wfe_share": 0.42}))),
]
for k, (label, formula, value) in enumerate(python_checks):
    r_ = 5 + k
    put(checks, f"B{r_}", label)
    put(checks, f"C{r_}", formula, '"€"#,##0.00', color=GREEN)
    put(checks, f"D{r_}", round(value, 4), '"€"#,##0.00', color=BLUE)
    put(checks, f"E{r_}", f"=ROUND(C{r_}-D{r_},4)", "0.00;(0.00);0.00")
    put(checks, f"F{r_}", f'=IF(ABS(E{r_})<0.01,"OK","Differs: were inputs changed?")').alignment = Alignment(horizontal="left", indent=1)
put(checks, "B11", "Python values are for the default switches. If you change a switch or an input, a gap is expected.", color=GREY)
put(checks, "B13", "Switches moved from their default (0 = none)")
put(checks, "C13", f"=IF({names['regime']}<>2,1,0)+IF({names['controls']}<>0,1,0)+IF({names['costs_adjust']}<>0,1,0)+IF({names['method']}<>1,1,0)", "0")
put(checks, "B14", "Sensitivity table 1, middle cell, against the DCF sheet (gap, €)")
put(checks, "C14", f"=ROUND(Sensitivity!E{T1 + 3}-DCF!C24,6)", "0.00")
put(checks, "B15", "WACC above perpetual growth")
put(checks, "C15", f'=IF({names["wacc"]}>{names["g"]},"OK","Error")', align="right")
put(checks, "B16", "Free cash flow 2030 rebuilt from EBITDA (gap, € million)")
put(checks, "C16", "=ROUND(Forecast!H21-Forecast!H15-Forecast!H18-Forecast!H19-Forecast!H20,6)", "0.00")

# ------------------------------------------------------------------------------------------------ Summary
summary = new_sheet("Summary", "ASML: DCF and trading multiples", "Share price at the close of 21 December 2026. All figures on this page are live, except the Monte Carlo probabilities.",
                    {"A": 2, "B": 50, "C": 16, "D": 16, "E": 16, "F": 82})
header(summary, 4, ["€ per share", "Value", "Share price", "Upside / (downside)", "How to read it"])
s_rows = [
    ("DCF, central case, no new export controls", f"=Sensitivity!C{T3 + 2}", "What the business is worth if China sales continue."),
    ("DCF, 10% of sales lost to export controls", f"=Sensitivity!E{T3 + 2}", "Costs do not adjust. Close to the share price: the market already assumes this case."),
    ("DCF, exit multiple of 20x", f"=Sensitivity!E{T4 + 3}", "Cross-check on the terminal value."),
    ("Peers, median EV / EBITDA 2027", "=Comps!D30", "Six equipment makers. ASML trades above all their medians."),
    ("Peers, median EV / EBIT 2027", "=Comps!D31", ""),
    ("Peers, median P/E 2027", "=Comps!D32", ""),
]
for k, (label, formula, note) in enumerate(s_rows):
    r_ = 5 + k
    put(summary, f"B{r_}", label, bold=k < 2)
    put(summary, f"C{r_}", formula, EURO, color=GREEN, bold=k < 2)
    put(summary, f"D{r_}", f"={names['price']}", EURO, color=GREEN)
    put(summary, f"E{r_}", f"=C{r_}/D{r_}-1", PCT, bold=k < 2)
    put(summary, f"F{r_}", note, color=GREY)
stress = pd.read_csv(ROOT / "results" / "asml_export_controls.csv", index_col=0)
band(summary, 13, "Probability that the share is worth less than its price (Python, 1,000,000 scenarios)", 6)
for r_, label, case in ((14, "No new export controls", "No new controls"), (15, "10% of sales lost, costs adjust", "Controls, costs adjust"),
                        (16, "10% of sales lost, costs do not adjust", "Controls, costs do not adjust")):
    put(summary, f"B{r_}", label)
    put(summary, f"C{r_}", round(float(stress.loc[case, "P(value < price)"]), 4), PCT, color=BLUE)
band(summary, 18, "Case currently selected on the Inputs sheet", 6)
for r_, label, formula, fmt in ((19, "Value per share", "=DCF!C29", EURO), (20, "Enterprise value (€bn)", f"=IF({names['method']}=1,DCF!C11,DCF!D11)/1000", '"€"#,##0.0'),
                                (21, "Terminal value / enterprise value", f"=IF({names['method']}=1,DCF!C12,DCF!D12)", PCT),
                                (22, "WACC", f"={names['wacc']}", PCT2), (23, "Revenue 2030 (€bn)", "=Forecast!H8/1000", '"€"#,##0.0'),
                                (24, "EBIT margin 2030", "=Forecast!H14", PCT)):
    put(summary, f"B{r_}", label)
    put(summary, f"C{r_}", formula, fmt, color=GREEN if formula.count("!") == 1 else BLACK)
band(summary, 26, "Sheets", 6)
guide = (("Inputs", "Every assumption with its source, and the four switches (yellow)."), ("WACC", "Cost of equity by the CAPM."),
         ("Forecast", "Income statement and free cash flow, 2025–2050."), ("DCF", "Two terminal values, equity bridge, value per share."),
         ("Comps", "Six peers, calendarised to 2027."), ("Sensitivity", "Four live two-way tables."),
         ("Football field", "All methods side by side."), ("Scenarios", "Calculations behind the sensitivity tables."), ("Checks", "Excel against Python, and internal controls."))
for k, (name, text) in enumerate(guide):
    put(summary, f"B{27 + k}", f'=HYPERLINK("#\'{name}\'!A1","{name}")', color=GREEN)
    put(summary, f"C{27 + k}", text)
put(summary, "B37", "Checks passed"); put(summary, "C37", '=COUNTIF(Checks!F5:F9,"OK")&" of 5"', align="right")
put(summary, "B39", "An analytical exercise based on public information. Not investment advice.", color=GREY, italic=True)

workbook._sheets = [workbook[n] for n in ("Summary", "Inputs", "WACC", "Forecast", "DCF", "Comps", "Sensitivity", "Football field", "Scenarios", "Checks")]
workbook.calculation.fullCalcOnLoad = True
workbook.save(OUTPUT)
print(f"Saved {OUTPUT}")
