# Consumer Fintech Sector Tracker

A quarterly competitive intelligence pipeline that turns raw company financials and a market event log into a ranked, ratable sector assessment.

**Author**: David Souwan, Data Analyst
**Stack**: Python (Pandas, NumPy), openpyxl, Microsoft Excel

---

## The problem

Northgate Research Partners is an independent equity research boutique covering consumer fintech across the UK and the US. The investment committee held eight quarters of reported financials for eight companies, plus a running log of market events, sitting in separate files that nobody had connected.

They could describe what each company reported. They could not say which ones were actually improving, which were buying growth with margin, or which apparent trends were real rather than noise.

## The headline finding

The sector grew revenue 36.6 percent over two years and gave back 266 basis points of EBITDA margin doing it.

Segment-level analysis showed the divergence is sharper than the headline:

| Segment | Revenue Q1 2024 | Revenue Q4 2025 | EBITDA margin Q1 2024 | EBITDA margin Q4 2025 |
|---|---|---|---|---|
| Wealth | $174.7m | $255.2m | 12.1% | 26.4% |
| Lending | $222.3m | $421.0m | 26.2% | 31.0% |
| Banking | $574.2m | $627.3m | 30.7% | 33.9% |
| Payments | $429.5m | $609.4m | 20.5% | 1.3% |

---

## Method

### 1. Derived metrics

Eighteen metrics computed per company-quarter: gross, EBITDA and net margins, opex ratio, ARPU, an LTV proxy, LTV to CAC ratio, market share, quarter on quarter and year on year growth.

```
LTV proxy      = (ARPU x gross margin) / quarterly churn
LTV to CAC     = LTV proxy / customer acquisition cost
Market share   = company revenue / total revenue of the covered universe
```

### 2. Trend detection

A least squares slope fitted across the eight quarters for revenue, margin and churn, paired with an R2 measuring how consistent that trend is.

This separates a real trajectory from volatility. Kettle showed a positive revenue slope but an R2 of 0.02 and three sign flips in quarterly growth: noise, not a trend. OakBridge showed an R2 of 0.999 with zero sign flips.

### 3. Scoring model

Four components of 25 points each, totalling 100.

| Component | Basis | Why this construction |
|---|---|---|
| Growth | 2Y revenue CAGR x trend R2 | Multiplying by R2 penalises erratic growth |
| Profitability | Latest EBITDA margin + 8 quarters of slope | Rewards direction, not only level |
| Efficiency | LTV to CAC at latest quarter | Tests whether growth is economic |
| Risk (inverted) | Volatility 40%, churn drift 40%, adverse events 20% | High score means low risk |

### 4. Ratings and quadrants

Overweight at 70 and above, Neutral 50 to 69, Underweight below 50.

Quadrants split at the median of the growth axis and the quality axis (mean of profitability and efficiency): Compounder, Growth at any cost, Cash generator, Structural decline.

---

## Results

| Rank | Company | Segment | Score | Rating | Quadrant |
|---|---|---|---|---|---|
| 1 | Brightfin | Lending | 76.8 | Overweight | Compounder |
| 2 | Vaultly | Wealth | 71.6 | Overweight | Compounder |
| 3 | OakBridge | Lending | 70.5 | Overweight | Compounder |
| 4 | Sterling | Banking | 63.0 | Neutral | Cash generator |
| 5 | Halcyon | Banking | 41.5 | Underweight | Structural decline |
| 6 | PayLoop | Payments | 32.9 | Underweight | Growth at any cost |
| 7 | NimbusPay | Payments | 10.5 | Underweight | Structural decline |
| 8 | Kettle | Wealth | 7.5 | Underweight | Structural decline |

**PayLoop looked like the sector winner and was not.** Revenue tripled over eight quarters. Underneath, gross margin fell from 61 to 49 percent, CAC rose from $38 to $88, churn doubled to 7.4 percent, and LTV to CAC landed at 1.41x. The company cut guidance in November 2025 and flagged marketing spend as unsustainable. The unit economics showed it four quarters earlier.

---

## Repository structure

```
.
├── data/
│   ├── quarterly_financials.csv     # 64 company-quarter records
│   ├── market_events.csv            # 24 sourced market events
│   ├── financials_enriched.csv      # With all derived metrics
│   ├── company_scorecard.csv        # Scores, ratings, quadrants
│   ├── sector_summary.csv           # Sector aggregates by quarter
│   └── segment_summary.csv          # Segment aggregates by quarter
├── scripts/
│   ├── generate_data.py             # Dataset construction
│   ├── analysis.py                  # Analysis pipeline
│   └── build_workbook.py            # Excel report generation
├── output/
│   ├── Northgate_Fintech_Sector_Tracker.xlsx
│   └── Northgate_Sector_Briefing.md
└── README.md
```

## Running it

```bash
pip install pandas numpy openpyxl
python scripts/generate_data.py
python scripts/analysis.py
python scripts/build_workbook.py
```

---

## Deliverables

**Excel workbook, 6 sheets**

- `Dashboard`: sector KPIs and four charts (revenue line, company trajectories, score bars, growth versus quality scatter)
- `Scorecard`: eight companies ranked, with conditional formatting on ratings and colour scales on component scores
- `Quarterly_Detail`: 64 records with 20 columns, filterable
- `Trend_Analysis`: slopes, R2, volatility, sign flips, margin and churn deltas in basis points
- `Market_Events`: 24 sourced events with materiality flags
- `Methodology`: full documentation of the scoring construction and its limitations

**Sector briefing**: one page committee note with the call, the supporting evidence, and four items to watch next quarter.

## Known limitations

Min-max rescaling is relative to this eight company universe, so adding or removing a name changes every score. Absolute thresholds would be required for cross-period comparison. The LTV proxy assumes constant churn, which overstates value for names with deteriorating retention. Eight quarters is a short window for slope fitting.

## Skills applied

Financial analysis, ratio construction and margin decomposition, trend detection with consistency testing, competitive benchmarking, market research and segment analysis, scoring model design, Excel reporting automation, executive communication.
