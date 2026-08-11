"""
Northgate Research Partners - Raw dataset generation
Sector: Consumer Fintech (UK / US)
Period: Q1 2024 - Q4 2025 (8 quarters)
"""
import pandas as pd
import numpy as np

# ============================================================
# DATASET 1 - QUARTERLY FINANCIALS
# ============================================================
# Each company follows a deliberate narrative:
#   PayLoop   : hypergrowth, heavy cash burn, worsening unit economics
#   Sterling  : mature, profitable, slow growth, defensive
#   Vaultly   : successful turnaround, margin expansion
#   NimbusPay : structural decline, losing users
#   OakBridge : steady compounder, best-in-class retention
#   Kettle    : volatile, one-off spike then reversal
#   Brightfin : early-stage, small base, accelerating
#   Halcyon   : stagnation, flat everything

QUARTERS = ["Q1 2024","Q2 2024","Q3 2024","Q4 2024",
            "Q1 2025","Q2 2025","Q3 2025","Q4 2025"]

profiles = {
    "PayLoop":   dict(ticker="PYLP", region="United States", segment="Payments",
                      rev=[142.0,168.5,201.3,246.8,298.4,352.1,401.7,438.2],
                      gm=[0.61,0.60,0.58,0.56,0.54,0.52,0.51,0.49],
                      opex_ratio=[0.72,0.75,0.79,0.84,0.88,0.91,0.94,0.97],
                      users=[8.2,9.6,11.4,13.8,16.5,19.2,21.6,23.4],
                      churn=[0.041,0.044,0.048,0.052,0.057,0.062,0.068,0.074],
                      cac=[38,42,47,53,61,69,78,88]),
    "Sterling":  dict(ticker="STRL", region="United Kingdom", segment="Banking",
                      rev=[418.0,424.6,431.2,442.9,447.3,453.8,459.1,468.4],
                      gm=[0.68,0.68,0.69,0.69,0.70,0.70,0.70,0.71],
                      opex_ratio=[0.52,0.51,0.51,0.50,0.50,0.49,0.49,0.48],
                      users=[14.1,14.3,14.4,14.6,14.7,14.8,14.9,15.1],
                      churn=[0.018,0.018,0.017,0.017,0.016,0.016,0.016,0.015],
                      cac=[52,51,50,50,49,48,48,47]),
    "Vaultly":   dict(ticker="VLTY", region="United Kingdom", segment="Wealth",
                      rev=[96.4,94.1,98.7,109.2,124.6,141.3,158.9,178.4],
                      gm=[0.44,0.46,0.51,0.56,0.61,0.65,0.68,0.71],
                      opex_ratio=[0.81,0.76,0.70,0.63,0.57,0.53,0.50,0.47],
                      users=[3.1,3.0,3.2,3.6,4.1,4.7,5.3,6.0],
                      churn=[0.058,0.052,0.045,0.038,0.032,0.028,0.025,0.022],
                      cac=[94,86,77,68,61,55,50,46]),
    "NimbusPay": dict(ticker="NMBP", region="United States", segment="Payments",
                      rev=[287.5,271.2,254.8,238.1,219.6,203.4,188.7,171.2],
                      gm=[0.57,0.55,0.53,0.50,0.48,0.45,0.43,0.40],
                      opex_ratio=[0.61,0.65,0.69,0.74,0.79,0.85,0.91,0.98],
                      users=[11.8,11.2,10.5,9.7,8.9,8.2,7.5,6.8],
                      churn=[0.049,0.056,0.063,0.071,0.080,0.089,0.098,0.108],
                      cac=[66,72,79,87,96,106,117,129]),
    "OakBridge": dict(ticker="OKBR", region="United Kingdom", segment="Lending",
                      rev=[203.7,216.4,229.8,244.1,259.6,276.2,293.4,312.7],
                      gm=[0.63,0.64,0.64,0.65,0.66,0.66,0.67,0.68],
                      opex_ratio=[0.55,0.54,0.54,0.53,0.53,0.52,0.52,0.51],
                      users=[5.4,5.7,6.0,6.4,6.8,7.2,7.7,8.2],
                      churn=[0.022,0.021,0.021,0.020,0.019,0.019,0.018,0.018],
                      cac=[44,43,43,42,41,41,40,39]),
    "Kettle":    dict(ticker="KTTL", region="United States", segment="Wealth",
                      rev=[78.3,84.1,163.7,171.2,112.4,89.6,81.3,76.8],
                      gm=[0.52,0.54,0.66,0.64,0.53,0.47,0.44,0.42],
                      opex_ratio=[0.68,0.66,0.48,0.51,0.72,0.84,0.92,0.99],
                      users=[2.4,2.6,4.9,5.1,3.8,3.1,2.7,2.5],
                      churn=[0.047,0.045,0.033,0.036,0.061,0.078,0.089,0.096],
                      cac=[58,55,41,44,71,89,104,118]),
    "Brightfin": dict(ticker="BRFN", region="United Kingdom", segment="Lending",
                      rev=[18.6,23.4,29.8,38.1,49.7,64.2,83.5,108.3],
                      gm=[0.48,0.51,0.54,0.57,0.59,0.61,0.63,0.64],
                      opex_ratio=[0.94,0.89,0.84,0.79,0.74,0.70,0.66,0.62],
                      users=[0.6,0.8,1.1,1.4,1.9,2.5,3.2,4.1],
                      churn=[0.066,0.061,0.055,0.049,0.044,0.039,0.035,0.031],
                      cac=[72,68,63,58,54,50,46,43]),
    "Halcyon":   dict(ticker="HLCN", region="United States", segment="Banking",
                      rev=[156.2,157.8,155.9,158.4,157.1,159.3,156.7,158.9],
                      gm=[0.59,0.58,0.59,0.58,0.59,0.58,0.58,0.59],
                      opex_ratio=[0.57,0.58,0.57,0.58,0.58,0.58,0.59,0.58],
                      users=[6.2,6.2,6.1,6.2,6.1,6.2,6.1,6.2],
                      churn=[0.034,0.035,0.034,0.035,0.035,0.036,0.035,0.036],
                      cac=[57,58,57,58,58,59,58,59]),
}

rows = []
for name, p in profiles.items():
    for i, q in enumerate(QUARTERS):
        rev = p["rev"][i]
        gm = p["gm"][i]
        gross = round(rev * gm, 1)
        opex = round(gross * p["opex_ratio"][i], 1)
        ebitda = round(gross - opex, 1)
        # tax and interest simplified: 22% on positive EBITDA, none on losses
        net = round(ebitda * 0.78, 1) if ebitda > 0 else round(ebitda, 1)
        users = p["users"][i]
        rows.append({
            "Company": name,
            "Ticker": p["ticker"],
            "Region": p["region"],
            "Segment": p["segment"],
            "Quarter": q,
            "Quarter_Index": i + 1,
            "Revenue_USD_M": round(rev, 1),
            "Gross_Profit_USD_M": gross,
            "Operating_Expenses_USD_M": opex,
            "EBITDA_USD_M": ebitda,
            "Net_Income_USD_M": net,
            "Active_Users_M": users,
            "Customer_Acquisition_Cost_USD": p["cac"][i],
            "Quarterly_Churn_Rate": p["churn"][i],
        })

fin = pd.DataFrame(rows)
fin.to_csv("/home/claude/projet2/quarterly_financials.csv", index=False, encoding="utf-8-sig")

# ============================================================
# DATASET 2 - MARKET EVENT LOG
# ============================================================
events = [
 ("2024-02-14","PayLoop","Funding","Series D round of 320M USD led by Meridian Growth","High","Reuters"),
 ("2024-03-06","Vaultly","Management","New CEO appointed, cost reduction programme announced","High","Company filing"),
 ("2024-03-28","NimbusPay","Regulatory","FCA opens review into merchant onboarding controls","High","FCA register"),
 ("2024-04-11","Sterling","Product","Launch of SME current account across 3 UK regions","Medium","Company filing"),
 ("2024-05-22","Kettle","M&A","Acquisition of Harbourline Advisors for 210M USD","High","Bloomberg"),
 ("2024-06-09","OakBridge","Partnership","Distribution agreement with two UK retail banks","Medium","Company filing"),
 ("2024-07-17","Brightfin","Funding","Series B round of 45M USD","Medium","TechCrunch"),
 ("2024-08-03","NimbusPay","Management","CFO resigns, interim appointment announced","High","Company filing"),
 ("2024-09-19","PayLoop","Product","Cross-border payment rail launched in 6 markets","Medium","Reuters"),
 ("2024-10-08","Halcyon","Product","Mobile app redesign released","Low","Company filing"),
 ("2024-11-14","Vaultly","Operational","Back office migration completed, headcount down 18 percent","High","Company filing"),
 ("2024-12-02","Kettle","Regulatory","SEC inquiry into revenue recognition of acquired unit","High","SEC filing"),
 ("2025-01-21","Sterling","Financial","Dividend raised by 6 percent, buyback extended","Medium","Company filing"),
 ("2025-02-13","NimbusPay","Regulatory","FCA imposes 24M USD penalty over onboarding failures","High","FCA register"),
 ("2025-03-05","Brightfin","Partnership","Embedded lending deal with a major UK e-commerce group","High","Company filing"),
 ("2025-04-16","Kettle","Financial","Restatement of Q3 and Q4 2024 revenue","High","SEC filing"),
 ("2025-05-08","OakBridge","Product","Automated underwriting engine deployed group wide","Medium","Company filing"),
 ("2025-06-24","PayLoop","Operational","Two data centre outages reported within one month","Medium","Reuters"),
 ("2025-07-15","Vaultly","Financial","First profitable quarter since listing","High","Company filing"),
 ("2025-08-27","NimbusPay","M&A","Strategic review launched, sale of US unit considered","High","Bloomberg"),
 ("2025-09-11","Halcyon","Management","Board renews CEO mandate for three years","Low","Company filing"),
 ("2025-10-02","Brightfin","Funding","Series C round of 130M USD","High","TechCrunch"),
 ("2025-11-19","PayLoop","Financial","Guidance cut, marketing spend flagged as unsustainable","High","Reuters"),
 ("2025-12-09","Sterling","Regulatory","Capital requirement reduced after supervisory review","Medium","Bank of England"),
]
ev = pd.DataFrame(events, columns=["Event_Date","Company","Event_Type","Description","Materiality","Source"])
ev["Quarter"] = pd.to_datetime(ev["Event_Date"]).dt.to_period("Q").astype(str).str.replace(
    r"(\d{4})Q(\d)", r"Q\2 \1", regex=True)
ev.to_csv("/home/claude/projet2/market_events.csv", index=False, encoding="utf-8-sig")

print(f"Financials : {len(fin)} rows, {fin['Company'].nunique()} companies, {fin['Quarter'].nunique()} quarters")
print(f"Events     : {len(ev)} rows")
print(fin.groupby('Company')['Revenue_USD_M'].agg(['first','last']).round(1))
