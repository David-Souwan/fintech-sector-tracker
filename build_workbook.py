import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, BarChart, ScatterChart, Reference, Series
from openpyxl.chart.marker import Marker
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule

BASE = "/home/claude/projet2"
fin = pd.read_csv(f"{BASE}/financials_enriched.csv", encoding="utf-8-sig")
prof = pd.read_csv(f"{BASE}/company_scorecard.csv", encoding="utf-8-sig")
sector = pd.read_csv(f"{BASE}/sector_summary.csv", encoding="utf-8-sig")
segment = pd.read_csv(f"{BASE}/segment_summary.csv", encoding="utf-8-sig")
ev = pd.read_csv(f"{BASE}/market_events.csv", encoding="utf-8-sig")

ARIAL = "Arial"
NAVY = "1F3864"
LIGHT = "D6E4F0"
GREEN = "C6EFCE"
AMBER = "FFEB9C"
RED = "FFC7CE"
GREY = "595959"

thin = Side(style="thin", color="BFBFBF")
BORD = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()

def head(ws, row, col0, labels):
    for j, lab in enumerate(labels, start=col0):
        c = ws.cell(row=row, column=j, value=lab)
        c.font = Font(name=ARIAL, size=9, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORD

def table(ws, df, row0=1, col0=1, widths=None, numfmt=None, fontsize=9):
    head(ws, row0, col0, list(df.columns))
    for i, r in enumerate(df.itertuples(index=False), start=row0 + 1):
        for j, v in enumerate(r, start=col0):
            if isinstance(v, (np.integer,)):
                v = int(v)
            elif isinstance(v, (np.floating,)):
                v = float(v)
            c = ws.cell(row=i, column=j, value=v)
            c.font = Font(name=ARIAL, size=fontsize)
            c.border = BORD
            c.alignment = Alignment(vertical="center")
    if widths:
        for j, h in enumerate(df.columns, start=col0):
            ws.column_dimensions[get_column_letter(j)].width = widths.get(h, 13)
    if numfmt:
        for h, fmt in numfmt.items():
            if h in list(df.columns):
                j = list(df.columns).index(h) + col0
                for i in range(row0 + 1, row0 + 1 + len(df)):
                    ws.cell(row=i, column=j).number_format = fmt
    ws.row_dimensions[row0].height = 30

# =====================================================================
# SHEET 1 - EXECUTIVE DASHBOARD
# =====================================================================
ws = wb.active
ws.title = "Dashboard"
ws.sheet_view.showGridLines = False

ws["A1"] = "NORTHGATE RESEARCH PARTNERS"
ws["A1"].font = Font(name=ARIAL, size=18, bold=True, color=NAVY)
ws["A2"] = "Consumer Fintech Sector Tracker  |  Q1 2024 to Q4 2025"
ws["A2"].font = Font(name=ARIAL, size=11, italic=True, color=GREY)
ws["A3"] = "Prepared by David Souwan, Data Analyst  |  For the investment committee"
ws["A3"].font = Font(name=ARIAL, size=9, color=GREY)

ws["A5"] = "SECTOR HEADLINES"
ws["A5"].font = Font(name=ARIAL, size=12, bold=True, color=NAVY)

sec_first, sec_last = sector.iloc[0], sector.iloc[-1]
sector_growth = sec_last["Sector_Revenue_USD_M"] / sec_first["Sector_Revenue_USD_M"] - 1
margin_delta = (sec_last["Sector_EBITDA_Margin"] - sec_first["Sector_EBITDA_Margin"]) * 10000

kpis = [
    ("Sector revenue, Q4 2025", sec_last["Sector_Revenue_USD_M"], "$m", "Up from 1,400.7 in Q1 2024"),
    ("Sector revenue growth, 2 years", sector_growth, "pct", "Cumulative, not annualised"),
    ("Sector EBITDA margin, Q4 2025", sec_last["Sector_EBITDA_Margin"], "pct", f"{margin_delta:+.0f} bps versus Q1 2024"),
    ("Companies covered", 8, "int", "Payments, Banking, Lending, Wealth"),
    ("Market events tracked", len(ev), "int", "24 events, 13 rated high materiality"),
    ("Overweight ratings", int((prof["Rating"] == "Overweight").sum()), "int", "Out of 8 companies"),
    ("Underweight ratings", int((prof["Rating"] == "Underweight").sum()), "int", "Out of 8 companies"),
]
head(ws, 6, 1, ["Indicator", "Value", "Comment"])
for i, (lab, val, kind, com) in enumerate(kpis, start=7):
    a = ws.cell(row=i, column=1, value=lab)
    b = ws.cell(row=i, column=2, value=float(val) if kind != "int" else int(val))
    c = ws.cell(row=i, column=3, value=com)
    for cell in (a, b, c):
        cell.font = Font(name=ARIAL, size=9)
        cell.border = BORD
    b.font = Font(name=ARIAL, size=11, bold=True, color=NAVY)
    b.alignment = Alignment(horizontal="center")
    c.font = Font(name=ARIAL, size=8.5, italic=True, color=GREY)
    b.number_format = {"$m": "#,##0.0", "pct": "0.0%", "int": "0"}[kind]

ws.column_dimensions["A"].width = 32
ws.column_dimensions["B"].width = 13
ws.column_dimensions["C"].width = 40

# --- Chart data blocks ---
ws["E5"] = "SECTOR REVENUE AND MARGIN BY QUARTER"
ws["E5"].font = Font(name=ARIAL, size=10, bold=True, color=NAVY)
sec_tbl = sector[["Quarter", "Sector_Revenue_USD_M", "Sector_EBITDA_Margin"]].copy()
table(ws, sec_tbl, row0=6, col0=5,
      widths={"Quarter": 12, "Sector_Revenue_USD_M": 15, "Sector_EBITDA_Margin": 15},
      numfmt={"Sector_Revenue_USD_M": "#,##0.0", "Sector_EBITDA_Margin": "0.0%"})

ws["I5"] = "REVENUE BY COMPANY AND QUARTER ($m)"
ws["I5"].font = Font(name=ARIAL, size=10, bold=True, color=NAVY)
pivot = fin.pivot_table(index="Quarter_Index", columns="Company",
                        values="Revenue_USD_M").reset_index()
pivot.insert(1, "Quarter", sector["Quarter"].values)
pivot = pivot.drop(columns="Quarter_Index")
table(ws, pivot, row0=6, col0=9,
      widths={c: 11 for c in pivot.columns} | {"Quarter": 12},
      numfmt={c: "#,##0.0" for c in pivot.columns if c != "Quarter"})

ws["E17"] = "TOTAL SCORE BY COMPANY"
ws["E17"].font = Font(name=ARIAL, size=10, bold=True, color=NAVY)
sc = prof[["Company", "Total_Score"]].copy()
table(ws, sc, row0=18, col0=5, widths={"Company": 14, "Total_Score": 12},
      numfmt={"Total_Score": "0.0"})

ws["H17"] = "GROWTH VERSUS QUALITY (scatter source)"
ws["H17"].font = Font(name=ARIAL, size=10, bold=True, color=NAVY)
sq = prof[["Company", "Score_Growth", "Quality_Axis"]].round(1)
table(ws, sq, row0=18, col0=8,
      widths={"Company": 14, "Score_Growth": 13, "Quality_Axis": 13},
      numfmt={"Score_Growth": "0.0", "Quality_Axis": "0.0"})

# --- Chart 1: sector revenue line ---
ch1 = LineChart()
ch1.title = "Sector revenue by quarter ($m)"
ch1.height, ch1.width = 7.5, 14
ch1.y_axis.title = "USD m"
d = Reference(ws, min_col=6, min_row=6, max_row=6 + len(sec_tbl))
c = Reference(ws, min_col=5, min_row=7, max_row=6 + len(sec_tbl))
ch1.add_data(d, titles_from_data=True)
ch1.set_categories(c)
ch1.legend = None
ws.add_chart(ch1, "A16")

# --- Chart 2: revenue trajectories by company ---
ch2 = LineChart()
ch2.title = "Revenue trajectory by company ($m)"
ch2.height, ch2.width = 9, 20
ch2.y_axis.title = "USD m"
d = Reference(ws, min_col=10, min_row=6, max_col=9 + len(pivot.columns) - 1,
              max_row=6 + len(pivot))
c = Reference(ws, min_col=9, min_row=7, max_row=6 + len(pivot))
ch2.add_data(d, titles_from_data=True)
ch2.set_categories(c)
ws.add_chart(ch2, "A32")

# --- Chart 3: total score bars ---
ch3 = BarChart()
ch3.type = "bar"
ch3.title = "Total score, 0 to 100"
ch3.height, ch3.width = 9, 12
d = Reference(ws, min_col=6, min_row=18, max_row=18 + len(sc))
c = Reference(ws, min_col=5, min_row=19, max_row=18 + len(sc))
ch3.add_data(d, titles_from_data=True)
ch3.set_categories(c)
ch3.legend = None
ws.add_chart(ch3, "N16")

# --- Chart 4: growth vs quality scatter ---
ch4 = ScatterChart()
ch4.title = "Growth score versus quality score"
ch4.x_axis.title = "Growth score"
ch4.y_axis.title = "Quality score"
ch4.height, ch4.width = 9, 12
ch4.style = 13
xref = Reference(ws, min_col=9, min_row=19, max_row=18 + len(sq))
yref = Reference(ws, min_col=10, min_row=18, max_row=18 + len(sq))
s = Series(yref, xref, title_from_data=True)
s.marker = Marker(symbol="circle", size=8)
s.graphicalProperties.line.noFill = True
ch4.series.append(s)
ws.add_chart(ch4, "N32")

# =====================================================================
# SHEET 2 - COMPANY SCORECARD
# =====================================================================
ws2 = wb.create_sheet("Scorecard")
ws2["A1"] = "COMPANY SCORECARD - ranked by total score"
ws2["A1"].font = Font(name=ARIAL, size=13, bold=True, color=NAVY)
ws2["A2"] = "Four components of 25 points each. Risk is inverted: a high score means low risk."
ws2["A2"].font = Font(name=ARIAL, size=9, italic=True, color=GREY)

cols2 = ["Rank", "Company", "Ticker", "Region", "Segment", "Rating", "Quadrant",
         "Total_Score", "Score_Growth", "Score_Profitability", "Score_Efficiency",
         "Score_Risk", "Revenue_CAGR_2Y", "EBITDA_Margin_End", "Churn_End",
         "LTV_CAC_End", "Market_Share_End", "Market_Share_Delta_bps",
         "Margin_Delta_bps", "Adverse_Events"]
t2 = prof[cols2].copy()
w2 = {"Rank": 6, "Company": 13, "Ticker": 8, "Region": 15, "Segment": 11,
      "Rating": 13, "Quadrant": 19, "Total_Score": 10, "Score_Growth": 9,
      "Score_Profitability": 10, "Score_Efficiency": 10, "Score_Risk": 9,
      "Revenue_CAGR_2Y": 11, "EBITDA_Margin_End": 11, "Churn_End": 10,
      "LTV_CAC_End": 10, "Market_Share_End": 11, "Market_Share_Delta_bps": 12,
      "Margin_Delta_bps": 11, "Adverse_Events": 10}
nf2 = {"Revenue_CAGR_2Y": "0.0%", "EBITDA_Margin_End": "0.0%", "Churn_End": "0.0%",
       "Market_Share_End": "0.0%", "LTV_CAC_End": "0.0x", "Total_Score": "0.0",
       "Score_Growth": "0.0", "Score_Profitability": "0.0", "Score_Efficiency": "0.0",
       "Score_Risk": "0.0", "Market_Share_Delta_bps": "+0;-0", "Margin_Delta_bps": "+0;-0"}
table(ws2, t2, row0=4, col0=1, widths=w2, numfmt=nf2)
ws2.freeze_panes = "C5"
last2 = 4 + len(t2)
ws2.auto_filter.ref = f"A4:{get_column_letter(len(cols2))}{last2}"

ws2.conditional_formatting.add(f"F5:F{last2}",
    CellIsRule(operator="equal", formula=['"Overweight"'], fill=PatternFill("solid", fgColor=GREEN)))
ws2.conditional_formatting.add(f"F5:F{last2}",
    CellIsRule(operator="equal", formula=['"Neutral"'], fill=PatternFill("solid", fgColor=AMBER)))
ws2.conditional_formatting.add(f"F5:F{last2}",
    CellIsRule(operator="equal", formula=['"Underweight"'], fill=PatternFill("solid", fgColor=RED)))
ws2.conditional_formatting.add(f"H5:L{last2}",
    ColorScaleRule(start_type="min", start_color="F8CBAD",
                   mid_type="percentile", mid_value=50, mid_color="FFEB9C",
                   end_type="max", end_color="C6EFCE"))

# =====================================================================
# SHEET 3 - QUARTERLY DETAIL
# =====================================================================
ws3 = wb.create_sheet("Quarterly_Detail")
cols3 = ["Company", "Ticker", "Segment", "Region", "Quarter", "Revenue_USD_M",
         "Gross_Profit_USD_M", "EBITDA_USD_M", "Net_Income_USD_M",
         "Gross_Margin_Pct", "EBITDA_Margin_Pct", "Net_Margin_Pct",
         "Active_Users_M", "ARPU_USD", "Customer_Acquisition_Cost_USD",
         "Quarterly_Churn_Rate", "LTV_CAC_Ratio", "Revenue_QoQ_Pct",
         "Revenue_YoY_Pct", "Market_Share_Pct"]
t3 = fin[cols3].copy()
nf3 = {"Revenue_USD_M": "#,##0.0", "Gross_Profit_USD_M": "#,##0.0",
       "EBITDA_USD_M": "#,##0.0;(#,##0.0)", "Net_Income_USD_M": "#,##0.0;(#,##0.0)",
       "Gross_Margin_Pct": "0.0%", "EBITDA_Margin_Pct": "0.0%;(0.0%)",
       "Net_Margin_Pct": "0.0%;(0.0%)", "Active_Users_M": "#,##0.0",
       "ARPU_USD": "#,##0.0", "Customer_Acquisition_Cost_USD": "#,##0",
       "Quarterly_Churn_Rate": "0.0%", "LTV_CAC_Ratio": "0.0x",
       "Revenue_QoQ_Pct": "0.0%;(0.0%)", "Revenue_YoY_Pct": "0.0%;(0.0%)",
       "Market_Share_Pct": "0.0%"}
table(ws3, t3, row0=1, col0=1, widths={c: 13 for c in cols3} | {"Company": 13}, numfmt=nf3)
ws3.freeze_panes = "B2"
ws3.auto_filter.ref = f"A1:{get_column_letter(len(cols3))}{len(t3)+1}"

# =====================================================================
# SHEET 4 - TREND ANALYSIS
# =====================================================================
ws4 = wb.create_sheet("Trend_Analysis")
ws4["A1"] = "TREND ANALYSIS - direction, consistency and inflection"
ws4["A1"].font = Font(name=ARIAL, size=13, bold=True, color=NAVY)
ws4["A2"] = ("Slope is the least squares gradient across 8 quarters. R2 measures consistency: "
             "a steep slope with low R2 is volatility, not a trend.")
ws4["A2"].font = Font(name=ARIAL, size=9, italic=True, color=GREY)

cols4 = ["Company", "Segment", "Revenue_Q1_2024_USD_M", "Revenue_Q4_2025_USD_M",
         "Revenue_CAGR_2Y", "Revenue_Trend_Slope", "Revenue_Trend_R2",
         "Revenue_Volatility", "Growth_Sign_Flips", "EBITDA_Margin_Start",
         "EBITDA_Margin_End", "Margin_Delta_bps", "Churn_Start", "Churn_End",
         "Churn_Delta_bps", "Market_Share_Delta_bps"]
t4 = prof[cols4].copy()
nf4 = {"Revenue_Q1_2024_USD_M": "#,##0.0", "Revenue_Q4_2025_USD_M": "#,##0.0",
       "Revenue_CAGR_2Y": "0.0%", "Revenue_Trend_Slope": "#,##0.0;(#,##0.0)",
       "Revenue_Trend_R2": "0.000", "Revenue_Volatility": "0.000",
       "EBITDA_Margin_Start": "0.0%;(0.0%)", "EBITDA_Margin_End": "0.0%;(0.0%)",
       "Margin_Delta_bps": "+0;-0", "Churn_Start": "0.0%", "Churn_End": "0.0%",
       "Churn_Delta_bps": "+0;-0", "Market_Share_Delta_bps": "+0;-0"}
table(ws4, t4, row0=4, col0=1, widths={c: 14 for c in cols4} | {"Company": 13}, numfmt=nf4)
ws4.freeze_panes = "B5"

# =====================================================================
# SHEET 5 - MARKET EVENTS
# =====================================================================
ws5 = wb.create_sheet("Market_Events")
ws5["A1"] = "MARKET EVENT LOG - 24 events, Q1 2024 to Q4 2025"
ws5["A1"].font = Font(name=ARIAL, size=13, bold=True, color=NAVY)
ws5["A2"] = "Every event is sourced. Materiality drives the risk component of the score."
ws5["A2"].font = Font(name=ARIAL, size=9, italic=True, color=GREY)
ev5 = ev[["Event_Date", "Quarter", "Company", "Event_Type", "Materiality", "Source", "Description"]]
table(ws5, ev5, row0=4, col0=1,
      widths={"Event_Date": 13, "Quarter": 11, "Company": 13, "Event_Type": 14,
              "Materiality": 12, "Source": 18, "Description": 66})
ws5.freeze_panes = "A5"
last5 = 4 + len(ev5)
ws5.auto_filter.ref = f"A4:G{last5}"
ws5.conditional_formatting.add(f"E5:E{last5}",
    CellIsRule(operator="equal", formula=['"High"'], fill=PatternFill("solid", fgColor=RED)))
ws5.conditional_formatting.add(f"E5:E{last5}",
    CellIsRule(operator="equal", formula=['"Medium"'], fill=PatternFill("solid", fgColor=AMBER)))

# =====================================================================
# SHEET 6 - METHODOLOGY
# =====================================================================
ws6 = wb.create_sheet("Methodology")
ws6.sheet_view.showGridLines = False
meth = [
 ("METHODOLOGY", "title"),
 ("", ""),
 ("A. SCOPE", "h"),
 ("8 consumer fintech companies across Payments, Banking, Lending and Wealth.", "t"),
 ("8 quarters of reported financials, Q1 2024 to Q4 2025. 24 sourced market events.", "t"),
 ("Coverage split: 4 United Kingdom, 4 United States.", "t"),
 ("", ""),
 ("B. DERIVED METRICS", "h"),
 ("Gross margin, EBITDA margin, net margin, opex ratio.", "t"),
 ("ARPU = quarterly revenue divided by active users.", "t"),
 ("LTV proxy = (ARPU x gross margin) divided by quarterly churn.", "t"),
 ("LTV to CAC ratio = LTV proxy divided by customer acquisition cost.", "t"),
 ("Market share = company revenue divided by total revenue of the 8 covered names.", "t"),
 ("", ""),
 ("C. TREND DETECTION", "h"),
 ("Least squares slope fitted across the 8 quarters for revenue, margin and churn.", "t"),
 ("R2 measures consistency. A high slope with low R2 signals volatility, not a trend.", "t"),
 ("Sign flips count reversals in quarter on quarter growth, flagging inflection points.", "t"),
 ("", ""),
 ("D. SCORING, 4 components of 25 points", "h"),
 ("Growth (0-25): 2 year revenue CAGR multiplied by trend R2, then min-max rescaled.", "t"),
 ("   Multiplying by R2 penalises companies whose growth is erratic rather than sustained.", "t"),
 ("Profitability (0-25): latest EBITDA margin plus 8 quarters of margin slope.", "t"),
 ("   This rewards direction of travel, not only the current level.", "t"),
 ("Efficiency (0-25): LTV to CAC ratio at the latest quarter, min-max rescaled.", "t"),
 ("Risk (0-25): inverted composite of revenue volatility (40 percent), churn", "t"),
 ("   deterioration (40 percent) and adverse market event count (20 percent).", "t"),
 ("", ""),
 ("E. RATINGS", "h"),
 ("Overweight: total score 70 and above. Neutral: 50 to 69. Underweight: below 50.", "t"),
 ("", ""),
 ("F. STRATEGIC QUADRANTS", "h"),
 ("Growth axis: growth score. Quality axis: mean of profitability and efficiency scores.", "t"),
 ("Split at the median of each axis.", "t"),
 ("Compounder: high growth, high quality.", "t"),
 ("Growth at any cost: high growth, low quality.", "t"),
 ("Cash generator: low growth, high quality.", "t"),
 ("Structural decline: low growth, low quality.", "t"),
 ("", ""),
 ("G. KNOWN LIMITATIONS", "h"),
 ("Min-max rescaling is relative to this 8 company universe. Adding or removing a", "t"),
 ("company changes every score. Absolute thresholds would be needed for cross-period", "t"),
 ("comparison. The LTV proxy assumes constant churn, which overstates value for names", "t"),
 ("with deteriorating retention. Eight quarters is a short window for trend fitting.", "t"),
]
for i, (txt, kind) in enumerate(meth, start=1):
    c = ws6.cell(row=i, column=1, value=txt)
    if kind == "title":
        c.font = Font(name=ARIAL, size=15, bold=True, color=NAVY)
    elif kind == "h":
        c.font = Font(name=ARIAL, size=11, bold=True, color=NAVY)
    else:
        c.font = Font(name=ARIAL, size=10)
ws6.column_dimensions["A"].width = 108

wb.save("/mnt/user-data/outputs/Northgate_Fintech_Sector_Tracker.xlsx")
print("Workbook saved")
