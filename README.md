# Commercial Engagement & Promotional ROI Analysis

An end-to-end commercial analytics pipeline covering data hygiene, Healthcare Provider (HCP) tier segmentation, log-linear prescription volume modeling, interactive scenario simulation, Power BI reporting, and automated executive summary reporting.

## 1. Project Overview

Pharmaceutical commercial teams must balance field representative engagement, digital promotional spending, and gross-to-net discounting across territories and HCP segments.

This project develops an end-to-end commercial analytics pipeline to standardize territory-month commercial data, evaluate promotional effectiveness, and identify regional and HCP tier-level performance patterns.

The analysis covers **180 territories over 24 months (January 2024 – December 2025)**, comprising 4,320 territory-month records.

The project evaluates the relationship between promotional investments, discounting strategies, and prescription volume, translating analytical findings into interactive reporting and scenario-based commercial decision support.

## 2. Key Highlights

| Metric | Value |
|---|---:|
| Total Territories | 180 |
| Analysis Period | 24 Months |
| Total Records | 4,320 |
| Total Net Sales | $213.90M |
| Total Prescription Volume | ~2.00M |
| Average Discount Rate | 8.00% |
| Log-Linear Model R² | ~0.9485 |

### Key Analytical Highlights

- **Data Standardization:** Cleaned and validated 4,320 territory-month commercial records.
- **HCP Tier Segmentation:** Classified commercial territories into three HCP tiers based on volume and growth potential.
- **Log-Linear Rx Modeling:** Evaluated multiplicative commercial drivers, promotional elasticity, and diminishing marginal returns.
- **Regional & Tier Analysis:** Examined commercial performance across four geographical regions and three HCP tiers.
- **Commercial Scenario Simulation:** Developed an interactive Excel simulator to evaluate promotional spending and discounting scenarios.
- **Power BI Reporting:** Created interactive dashboards to explore commercial KPIs and performance trends.
- **Executive Reporting:** Generated a four-slide executive summary presentation highlighting analytical findings and strategic recommendations.

## 3. Dataset Description

The project uses territory-month-level pharmaceutical commercial data covering promotional engagement, expenditure, discounting, competitive conditions, prescription volume, and net sales.

### Dataset Scope

- **Territories:** 180
- **Time Period:** January 2024 – December 2025
- **Observation Frequency:** Monthly
- **Total Records:** 4,320

### Commercial Variables

| Variable | Description |
|---|---|
| `rep_calls` | Field representative calls |
| `rep_spend_usd` | Representative promotional spending in USD |
| `digital_spend_usd` | Digital promotional spending in USD |
| `discount_pct` | Discount percentage |
| `competitor_share` | Competitor share |
| `rx_volume` | Prescription volume |
| `net_sales_usd` | Net sales in USD |
| `hcp_tier` | HCP tier classification |
| `region` | Geographical region |
| `territory` | Commercial territory |
| `month` | Monthly observation period |

## 4. Project Methodology

### Stage 1: Data Cleaning & Quality Control

Standardized and validated the raw pharmaceutical commercial dataset.

Key activities:
- Data hygiene and standardization.
- Validation of territory-month records.
- Identification and handling of data inconsistencies.
- Preparation of the cleaned commercial dataset.
- Documentation of validation checks and corrections.

**Deliverables:**
- `cleaned_pharma_commercial.csv`
- `qc_audit_report.md`

### Stage 2: HCP Tier Segmentation

Segmented commercial territories into three HCP categories:

| HCP Tier | Classification |
|---|---|
| Tier 1 | High Volume |
| Tier 2 | Growth |
| Tier 3 | Emerging |

The segmentation supports comparative analysis of commercial performance and promotional effectiveness across HCP tiers.

### Stage 3: Log-Linear Prescription Volume Modeling

Developed a log-linear regression model to evaluate the relationship between commercial engagement, promotional expenditure, discounting, competitive share, and prescription volume.

The model focuses on the following commercial drivers:

- `rep_calls`
- `rep_spend_usd`
- `digital_spend_usd`
- `discount_pct`
- `competitor_share`

**Model Performance:**

- R²: Approximately 0.9485.
- Evaluation of promotional elasticity.
- Assessment of multiplicative commercial relationships.
- Analysis of diminishing marginal returns.

### Stage 4: Statistical Model Validation

Performed statistical validation to evaluate model performance and differences across HCP tiers and geographical regions.

Key validation outputs include:

- Log-linear regression model metrics.
- Model diagnostics.
- Residual normality checks.
- Tukey post-hoc comparisons by HCP tier.
- Tukey post-hoc comparisons by region.
- Formula validation.
- Statistical validation reports.

### Stage 5: Commercial ROI & What-If Simulation

Developed an interactive Excel-based simulator to evaluate alternative promotional spending and discounting scenarios.

**Scenario variables:**
- Representative promotional spending.
- Digital promotional spending.
- Discount percentages.

**Projected outcomes:**
- Prescription volume.
- Net sales lift.

The simulator enables scenario testing to understand how changes in commercial investment and discounting strategies influence projected commercial performance.

**Deliverable:** `commercial_roi_simulator.xlsx`

### Stage 6: Power BI Dashboard Development

Developed an interactive Power BI dashboard for commercial performance reporting.

**Dashboard components:**
- KPI cards.
- Monthly net sales trends.
- Regional prescription volume comparisons.
- Digital spending versus prescription volume analysis.
- Dynamic filtering by geographical region and HCP tier.

Selecting different regions, HCP tiers, and other filters dynamically updates the dashboard visualizations and KPIs.

**Deliverables:**
- `commercial_dashboard.pbix`

### Stage 7: Executive Summary Reporting

Generated a four-slide executive summary presentation covering:

1. Business scope and dataset overview.
2. Log-linear modeling results.
3. Power BI dashboard views.
4. Strategic recommendations.

**Deliverable:** `Commercial_Analytics_Executive_Summary.pdf`

## 5. Regional & HCP Tier Analysis

The project evaluates commercial performance across four geographical regions:

- North
- South
- East
- West

Performance is also examined across three HCP tiers:

- Tier 1 – High Volume
- Tier 2 – Growth
- Tier 3 – Emerging

The analysis includes regional and tier-level performance summaries, territory segmentation, budget allocation, and sales forecast tables.

## 6. Strategic Takeaways

### 1. Protect & Retain Tier 1 Accounts

High-volume accounts anchor net sales and prescription volume across all four regions.

**Strategic direction:**
- Maintain high-touch engagement.
- Monitor discount leakage.
- Protect high-volume accounts.

### 2. Scale High-ROI Tier 2 Growth Pockets

Reallocate incremental commercial effort toward responsive Tier 2 segments, particularly in leading regions such as South and North.

**Strategic direction:**
- Focus on Tier 2 growth opportunities.
- Optimize commercial engagement.
- Prioritize leading regional segments.

### 3. Govern Discounting with Sensitivity Testing

Use scenario simulation to verify whether discount concessions generate net-positive volume and revenue lift before broad deployment.

**Strategic direction:**
- Evaluate alternative discounting scenarios.
- Examine projected prescription volume changes.
- Assess net sales impact before implementing broader discount strategies.

## 7. Repository Structure

```text
commercial-engagement-promotional-roi/
│
├── data/
│   ├── raw_pharma_commercial.csv
│   ├── cleaned_pharma_commercial.csv
│   └── qc_audit_report.md
│
├── src/
│   ├── Python Scripts (6)
│   └── R Script (1)
│
├── outputs/
│   ├── Cleaned & Segmented Analytics Outputs
│   ├── Regional & Tier Performance Summaries
│   ├── Territory Segmentation
│   ├── Budget Allocation Tables
│   ├── Sales Forecast Tables
│   ├── Statistical Model Outputs
│   ├── Model Diagnostics
│   ├── Residual Normality Checks
│   ├── Tukey Post-hoc Comparisons
│   ├── Statistical Validation Reports
│   ├── commercial_roi_simulator.xlsx
│   ├── commercial_dashboard.pbix
│   ├── commercial_dashboard.pdf
│   └── Commercial_Analytics_Executive_Summary.pdf
│
└── README.md
```

## 8. Tools & Technologies

| Technology | Application |
|---|---|
| Python | Commercial analytics pipeline |
| R | Statistical modeling and validation |
| Excel | Interactive scenario simulation |
| Power BI | Interactive dashboard reporting |

## 9. Project Deliverables

| Category | Deliverable |
|---|---|
| Raw Data | `raw_pharma_commercial.csv` |
| Cleaned Data | `cleaned_pharma_commercial.csv` |
| Quality Control | `qc_audit_report.md` |
| Analytics | Regional and tier-level performance summaries |
| Segmentation | Territory segmentation outputs |
| Budget Analysis | Budget allocation tables |
| Forecasting | Sales forecast tables |
| Statistical Analysis | Log-linear regression metrics and diagnostics |
| Model Validation | Residual checks, Tukey comparisons, and validation reports |
| Scenario Simulation | `commercial_roi_simulator.xlsx` |
| Business Intelligence | `commercial_dashboard.pbix` |
| Dashboard Report | `commercial_dashboard.pdf` |
| Executive Reporting | `Commercial_Analytics_Executive_Summary.pdf` |

## 10. Project Summary

**Project Title:** Commercial Engagement & Promotional ROI Analysis

**Domain:** Pharmaceutical Commercial Analytics

**Dataset:** 4,320 Territory-Month Records

**Analysis Period:** January 2024 – December 2025

**Primary Outcome:** Prescription Volume (`rx_volume`)

**Key Analytical Areas:**
- Data Hygiene
- HCP Tier Segmentation
- Log-Linear Regression Modeling
- Promotional Elasticity
- Statistical Validation
- Commercial ROI Scenario Simulation
- Power BI Dashboard Reporting
- Executive Summary Reporting

This project integrates commercial data standardization, statistical modeling, interactive scenario simulation, and business intelligence reporting to evaluate pharmaceutical commercial performance and support data-driven commercial decision-making.

Note: The commercial engagement, prescription volume, and net sales figures in this repository are simulated/synthetic for portfolio demonstration and do not represent real-world or proprietary company data.
