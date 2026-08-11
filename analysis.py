"""
=============================================================================
NORTHGATE RESEARCH PARTNERS
Consumer Fintech Sector Tracker - Q1 2024 to Q4 2025
=============================================================================
Author  : David Souwan, Data Analyst
Purpose : Turn 8 quarters of raw financials and a 24-event market log into a
          ranked competitive assessment the investment committee can act on.

Pipeline
  1. Load and validate
  2. Derive financial ratios and growth metrics
  3. Compute market share and sector aggregates
  4. Detect trends (direction, consistency, inflection points)
  5. Score each company: Growth, Profitability, Efficiency, Risk
  6. Rank and classify into strategic quadrants
  7. Export analysis tables
=============================================================================
"""
import pandas as pd
import numpy as np

BASE = "/home/claude/projet2"

# -----------------------------------------------------------------------------
# 1. LOAD AND VALIDATE
# -----------------------------------------------------------------------------
fin = pd.read_csv(f"{BASE}/quarterly_financials.csv", encoding="utf-8-sig")
ev = pd.read_csv(f"{BASE}/market_events.csv", encoding="utf-8-sig")

fin = fin.sort_values(["Company", "Quarter_Index"]).reset_index(drop=True)

validation = {
    "Rows loaded": len(fin),
    "Companies": fin["Company"].nunique(),
    "Quarters": fin["Quarter"].nunique(),
    "Missing values": int(fin.isna().sum().sum()),
    "Duplicate company-quarter pairs": int(fin.duplicated(["Company", "Quarter"]).sum()),
    "Negative revenue rows": int((fin["Revenue_USD_M"] < 0).sum()),
    "Market events logged": len(ev),
}

# -----------------------------------------------------------------------------
# 2. FINANCIAL RATIOS AND GROWTH
# -----------------------------------------------------------------------------
fin["Gross_Margin_Pct"] = fin["Gross_Profit_USD_M"] / fin["Revenue_USD_M"]
fin["EBITDA_Margin_Pct"] = fin["EBITDA_USD_M"] / fin["Revenue_USD_M"]
fin["Net_Margin_Pct"] = fin["Net_Income_USD_M"] / fin["Revenue_USD_M"]
fin["Opex_Ratio_Pct"] = fin["Operating_Expenses_USD_M"] / fin["Revenue_USD_M"]
fin["ARPU_USD"] = (fin["Revenue_USD_M"] * 1_000_000) / (fin["Active_Users_M"] * 1_000_000)

# Lifetime value proxy: quarterly ARPU x gross margin / churn
fin["LTV_USD"] = (fin["ARPU_USD"] * fin["Gross_Margin_Pct"]) / fin["Quarterly_Churn_Rate"]
fin["LTV_CAC_Ratio"] = fin["LTV_USD"] / fin["Customer_Acquisition_Cost_USD"]

g = fin.groupby("Company")
fin["Revenue_QoQ_Pct"] = g["Revenue_USD_M"].pct_change()
fin["Revenue_YoY_Pct"] = g["Revenue_USD_M"].pct_change(periods=4)
fin["Users_QoQ_Pct"] = g["Active_Users_M"].pct_change()
fin["EBITDA_Margin_Delta_bps"] = g["EBITDA_Margin_Pct"].diff() * 10_000

# -----------------------------------------------------------------------------
# 3. MARKET SHARE AND SECTOR AGGREGATES
# -----------------------------------------------------------------------------
sector_rev = fin.groupby("Quarter_Index")["Revenue_USD_M"].transform("sum")
fin["Market_Share_Pct"] = fin["Revenue_USD_M"] / sector_rev

sector = fin.groupby(["Quarter_Index", "Quarter"], as_index=False).agg(
    Sector_Revenue_USD_M=("Revenue_USD_M", "sum"),
    Sector_EBITDA_USD_M=("EBITDA_USD_M", "sum"),
    Sector_Users_M=("Active_Users_M", "sum"),
    Avg_Gross_Margin=("Gross_Margin_Pct", "mean"),
    Avg_Churn=("Quarterly_Churn_Rate", "mean"),
)
sector["Sector_EBITDA_Margin"] = sector["Sector_EBITDA_USD_M"] / sector["Sector_Revenue_USD_M"]
sector["Sector_Revenue_QoQ_Pct"] = sector["Sector_Revenue_USD_M"].pct_change()

segment = fin.groupby(["Segment", "Quarter_Index"], as_index=False).agg(
    Revenue_USD_M=("Revenue_USD_M", "sum"),
    EBITDA_USD_M=("EBITDA_USD_M", "sum"),
)
segment["EBITDA_Margin"] = segment["EBITDA_USD_M"] / segment["Revenue_USD_M"]

# -----------------------------------------------------------------------------
# 4. TREND DETECTION
# -----------------------------------------------------------------------------
def trend_metrics(sub, column):
    """Least squares slope over the 8 quarters, normalised by the mean level.
    R squared measures how consistent the trend is: a high slope with low R2
    is a volatile series, not a trend."""
    x = sub["Quarter_Index"].values.astype(float)
    y = sub[column].values.astype(float)
    slope, intercept = np.polyfit(x, y, 1)
    pred = slope * x + intercept
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return slope, r2, slope / abs(y.mean()) if y.mean() != 0 else 0.0

records = []
for company, sub in fin.groupby("Company"):
    sub = sub.sort_values("Quarter_Index")
    rev_slope, rev_r2, rev_norm = trend_metrics(sub, "Revenue_USD_M")
    mar_slope, mar_r2, _ = trend_metrics(sub, "EBITDA_Margin_Pct")
    chu_slope, chu_r2, _ = trend_metrics(sub, "Quarterly_Churn_Rate")

    first_rev, last_rev = sub["Revenue_USD_M"].iloc[0], sub["Revenue_USD_M"].iloc[-1]
    cagr_2y = (last_rev / first_rev) ** (1 / 2) - 1  # 8 quarters = 2 years

    # Inflection: largest sign reversal in QoQ growth
    qoq = sub["Revenue_QoQ_Pct"].dropna().values
    sign_flips = int(np.sum(np.diff(np.sign(qoq)) != 0))
    volatility = float(np.std(qoq))

    records.append({
        "Company": company,
        "Ticker": sub["Ticker"].iloc[0],
        "Region": sub["Region"].iloc[0],
        "Segment": sub["Segment"].iloc[0],
        "Revenue_Q1_2024_USD_M": round(first_rev, 1),
        "Revenue_Q4_2025_USD_M": round(last_rev, 1),
        "Revenue_CAGR_2Y": round(cagr_2y, 4),
        "Revenue_Trend_Slope": round(rev_slope, 2),
        "Revenue_Trend_R2": round(rev_r2, 3),
        "Revenue_Volatility": round(volatility, 4),
        "Growth_Sign_Flips": sign_flips,
        "EBITDA_Margin_Start": round(sub["EBITDA_Margin_Pct"].iloc[0], 4),
        "EBITDA_Margin_End": round(sub["EBITDA_Margin_Pct"].iloc[-1], 4),
        "EBITDA_Margin_Slope": round(mar_slope, 5),
        "Churn_Start": round(sub["Quarterly_Churn_Rate"].iloc[0], 4),
        "Churn_End": round(sub["Quarterly_Churn_Rate"].iloc[-1], 4),
        "Churn_Slope": round(chu_slope, 6),
        "LTV_CAC_End": round(sub["LTV_CAC_Ratio"].iloc[-1], 2),
        "Market_Share_Start": round(sub["Market_Share_Pct"].iloc[0], 4),
        "Market_Share_End": round(sub["Market_Share_Pct"].iloc[-1], 4),
    })

prof = pd.DataFrame(records)
prof["Market_Share_Delta_bps"] = (prof["Market_Share_End"] - prof["Market_Share_Start"]) * 10_000
prof["Margin_Delta_bps"] = (prof["EBITDA_Margin_End"] - prof["EBITDA_Margin_Start"]) * 10_000
prof["Churn_Delta_bps"] = (prof["Churn_End"] - prof["Churn_Start"]) * 10_000

# Event counts by materiality
ev_counts = ev.pivot_table(index="Company", columns="Materiality",
                            values="Event_Date", aggfunc="count").fillna(0)
for col in ["High", "Medium", "Low"]:
    if col not in ev_counts.columns:
        ev_counts[col] = 0
ev_counts = ev_counts.rename(columns={"High": "Events_High", "Medium": "Events_Medium",
                                       "Low": "Events_Low"}).reset_index()
neg_types = ["Regulatory"]
neg = ev[(ev["Event_Type"].isin(neg_types)) | (ev["Description"].str.contains(
    "resign|penalty|Restatement|inquiry|outage|cut|review", case=False))]
neg_counts = neg.groupby("Company").size().rename("Adverse_Events").reset_index()

prof = prof.merge(ev_counts, on="Company", how="left").merge(neg_counts, on="Company", how="left")
prof[["Events_High", "Events_Medium", "Events_Low", "Adverse_Events"]] = \
    prof[["Events_High", "Events_Medium", "Events_Low", "Adverse_Events"]].fillna(0).astype(int)

# -----------------------------------------------------------------------------
# 5. SCORING
# -----------------------------------------------------------------------------
def rescale(s, invert=False):
    """Min-max to 0-25. Inverting means lower raw value scores higher."""
    lo, hi = s.min(), s.max()
    out = (s - lo) / (hi - lo) if hi > lo else pd.Series(0.5, index=s.index)
    return (1 - out) * 25 if invert else out * 25

# Growth (0-25): 2Y revenue CAGR, penalised when the trend is inconsistent
prof["Growth_Quality"] = prof["Revenue_CAGR_2Y"] * prof["Revenue_Trend_R2"]
prof["Score_Growth"] = rescale(prof["Growth_Quality"])

# Profitability (0-25): end margin plus the direction it is moving
prof["Profitability_Composite"] = prof["EBITDA_Margin_End"] + prof["EBITDA_Margin_Slope"] * 8
prof["Score_Profitability"] = rescale(prof["Profitability_Composite"])

# Efficiency (0-25): unit economics, LTV to CAC at the latest quarter
prof["Score_Efficiency"] = rescale(prof["LTV_CAC_End"])

# Risk (0-25): lower is better. Combines revenue volatility, rising churn,
# and the count of adverse market events.
prof["Risk_Composite"] = (
    rescale(prof["Revenue_Volatility"]) * 0.4
    + rescale(prof["Churn_Delta_bps"]) * 0.4
    + rescale(prof["Adverse_Events"]) * 0.2
)
prof["Score_Risk"] = 25 - prof["Risk_Composite"]

prof["Total_Score"] = (prof["Score_Growth"] + prof["Score_Profitability"]
                       + prof["Score_Efficiency"] + prof["Score_Risk"]).round(1)
for c in ["Score_Growth", "Score_Profitability", "Score_Efficiency", "Score_Risk"]:
    prof[c] = prof[c].round(1)

# -----------------------------------------------------------------------------
# 6. RANK AND CLASSIFY
# -----------------------------------------------------------------------------
prof = prof.sort_values("Total_Score", ascending=False).reset_index(drop=True)
prof.insert(0, "Rank", range(1, len(prof) + 1))

growth_median = prof["Score_Growth"].median()
quality_median = ((prof["Score_Profitability"] + prof["Score_Efficiency"]) / 2).median()
prof["Quality_Axis"] = (prof["Score_Profitability"] + prof["Score_Efficiency"]) / 2

def quadrant(r):
    hi_g = r["Score_Growth"] >= growth_median
    hi_q = r["Quality_Axis"] >= quality_median
    if hi_g and hi_q:
        return "Compounder"
    if hi_g and not hi_q:
        return "Growth at any cost"
    if not hi_g and hi_q:
        return "Cash generator"
    return "Structural decline"

prof["Quadrant"] = prof.apply(quadrant, axis=1)

def rating(s):
    if s >= 70:
        return "Overweight"
    if s >= 50:
        return "Neutral"
    return "Underweight"

prof["Rating"] = prof["Total_Score"].apply(rating)

# -----------------------------------------------------------------------------
# 7. EXPORT
# -----------------------------------------------------------------------------
fin.to_csv(f"{BASE}/financials_enriched.csv", index=False, encoding="utf-8-sig")
prof.to_csv(f"{BASE}/company_scorecard.csv", index=False, encoding="utf-8-sig")
sector.to_csv(f"{BASE}/sector_summary.csv", index=False, encoding="utf-8-sig")
segment.to_csv(f"{BASE}/segment_summary.csv", index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    print("--- VALIDATION ---")
    for k, v in validation.items():
        print(f"  {k:34}: {v}")
    print("\n--- SECTOR ---")
    print(sector[["Quarter", "Sector_Revenue_USD_M", "Sector_EBITDA_Margin",
                  "Sector_Revenue_QoQ_Pct"]].round(4).to_string(index=False))
    print("\n--- SCORECARD ---")
    print(prof[["Rank", "Company", "Segment", "Total_Score", "Score_Growth",
                "Score_Profitability", "Score_Efficiency", "Score_Risk",
                "Quadrant", "Rating"]].to_string(index=False))
