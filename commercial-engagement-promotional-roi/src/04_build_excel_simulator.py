from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

BASE_DIR = Path(".")
DATA_PATH = BASE_DIR / "data" / "cleaned_pharma_commercial.csv"
OUT_DIR = BASE_DIR / "outputs"
OUT_XLSX = OUT_DIR / "commercial_roi_simulator.xlsx"

df = pd.read_csv(DATA_PATH)

# Ensure derived columns exist
if "total_promo_spend" not in df.columns:
    df["total_promo_spend"] = df["rep_spend_usd"] + df["digital_spend_usd"]
if "promo_roi" not in df.columns:
    df["promo_roi"] = (df["net_sales_usd"] - df["total_promo_spend"]) / df["total_promo_spend"]

# Aggregate baseline KPIs (monthly average across dataset)
monthly_kpis = df.groupby("month", as_index=False).agg(
    rx_volume=("rx_volume", "sum"),
    net_sales_usd=("net_sales_usd", "sum"),
    rep_calls=("rep_calls", "sum"),
    rep_spend_usd=("rep_spend_usd", "sum"),
    digital_spend_usd=("digital_spend_usd", "sum"),
    total_promo_spend=("total_promo_spend", "sum"),
    discount_pct=("discount_pct", "mean"),
)

base_rx = round(monthly_kpis["rx_volume"].mean(), 2)
base_sales = round(monthly_kpis["net_sales_usd"].mean(), 2)
base_rep_calls = round(monthly_kpis["rep_calls"].mean(), 2)
base_rep_spend = round(monthly_kpis["rep_spend_usd"].mean(), 2)
base_dig_spend = round(monthly_kpis["digital_spend_usd"].mean(), 2)
base_disc = round(monthly_kpis["discount_pct"].mean(), 2)
avg_price_per_rx = round(
    (df["net_sales_usd"] / (df["rx_volume"] * (1 - df["discount_pct"] / 100))).mean(), 2
)

# Read R regression coefficients if available
coef_path = OUT_DIR / "03_rx_regression_coefficients.csv"
if coef_path.exists():
    coef_df = pd.read_csv(coef_path)[["Variable", "Estimate", "Std_Error", "t_value", "p_value"]]
    b_log_rep = float(coef_df.loc[coef_df["Variable"] == "log_rep_calls", "Estimate"].values[0])
    b_log_dig = float(coef_df.loc[coef_df["Variable"] == "log_digital_spend", "Estimate"].values[0])
    b_disc = float(coef_df.loc[coef_df["Variable"] == "discount_pct", "Estimate"].values[0])
else:
    coef_df = pd.DataFrame(
        {
            "Variable": ["log_rep_calls", "log_digital_spend", "discount_pct"],
            "Estimate": [11.8195, 13.2217, 2.9052],
        }
    )
    b_log_rep, b_log_dig, b_disc = 11.8195, 13.2217, 2.9052

# Regional & Tier Summary
seg_col = "commercial_segment" if "commercial_segment" in df.columns else "hcp_tier"
seg_summary = (
    df.groupby(["region", "hcp_tier"], as_index=False)
    .agg(
        records=("territory_id", "count"),
        avg_rx_volume=("rx_volume", "mean"),
        avg_net_sales_usd=("net_sales_usd", "mean"),
        avg_rep_calls=("rep_calls", "mean"),
        avg_digital_spend=("digital_spend_usd", "mean"),
        avg_promo_roi=("promo_roi", "mean"),
    )
    .round(2)
)

wb = Workbook()

# Styling definitions
header_fill = PatternFill("solid", fgColor="1B4F72")
sub_fill = PatternFill("solid", fgColor="D6EAF8")
input_fill = PatternFill("solid", fgColor="FCF3CF")
accent_fill = PatternFill("solid", fgColor="E8F8F5")
header_font = Font(bold=True, color="FFFFFF", size=11)
bold_font = Font(bold=True, size=11)
title_font = Font(bold=True, size=14, color="1B4F72")
thin_border = Border(
    left=Side(style="thin", color="D5D8DC"),
    right=Side(style="thin", color="D5D8DC"),
    top=Side(style="thin", color="D5D8DC"),
    bottom=Side(style="thin", color="D5D8DC"),
)

# TAB 1: What_If_Simulator
ws = wb.active
ws.title = "What_If_Simulator"

ws["A1"] = "Commercial Engagement & Promotional ROI Analysis — Promotional Budget & ROI What-If Simulator"
ws["A1"].font = title_font
ws["A2"] = "Edit the yellow input cells (C6:C8) to simulate monthly territory portfolio impact using R log-linear elasticity."

# Inputs Block
ws["A4"] = "1. SCENARIO LEVERS (EDIT YELLOW CELLS)"
ws["A4"].font = bold_font
ws["A5"], ws["B5"], ws["C5"] = "Lever", "Baseline Value", "Scenario Change / Target"
for col in ("A5", "B5", "C5"):
    ws[col].fill = header_fill
    ws[col].font = header_font

inputs = [
    ("Rep Calls Change (%)", 0.0, 0.15, "0.0%"),
    ("Digital Spend Change (%)", 0.0, 0.20, "0.0%"),
    ("Target Discount (%)", base_disc / 100.0, base_disc / 100.0, "0.0%"),
]
for idx, (label, base_val, scen_val, num_fmt) in enumerate(inputs, start=6):
    ws[f"A{idx}"] = label
    ws[f"B{idx}"] = base_val
    ws[f"C{idx}"] = scen_val
    ws[f"B{idx}"].number_format = num_fmt
    ws[f"C{idx}"].number_format = num_fmt
    ws[f"C{idx}"].fill = input_fill
    ws[f"C{idx}"].font = bold_font

# Reference Parameters (Hidden/Helper Block in E5:F11)
ws["E4"] = "MODEL PARAMETERS (FROM R SCRIPT 03)"
ws["E4"].font = bold_font
params = [
    ("Territories per Month", round(len(df) / df["month"].nunique(), 0)),
    ("Avg Gross Price / Rx ($)", avg_price_per_rx),
    ("Beta: log(Rep Calls)", round(b_log_rep, 4)),
    ("Beta: log(Digital Spend/100)", round(b_log_dig, 4)),
    ("Beta: Discount (%)", round(b_disc, 4)),
]
for idx, (p_name, p_val) in enumerate(params, start=5):
    ws[f"E{idx}"] = p_name
    ws[f"F{idx}"] = p_val
    ws[f"E{idx}"].fill = sub_fill

# Outputs Comparison Table
ws["A11"] = "2. MONTHLY PORTFOLIO IMPACT (BASELINE VS. SIMULATED)"
ws["A11"].font = bold_font
headers = ["Commercial Metric", "Baseline Monthly", "Simulated Monthly", "Incremental Change", "% Change"]
for c_idx, h in enumerate(headers, start=1):
    cell = ws.cell(row=12, column=c_idx, value=h)
    cell.fill = header_fill
    cell.font = header_font

rows_spec = [
    ("Total Rep Calls", base_rep_calls, "=B13*(1+C6)", "#,##0"),
    ("Rep Field Spend ($)", base_rep_spend, "=B14*(1+C6)", "$#,##0"),
    ("Digital Campaign Spend ($)", base_dig_spend, "=B15*(1+C7)", "$#,##0"),
    ("Total Promotional Spend ($)", "=B14+B15", "=C14+C15", "$#,##0"),
    (
        "Projected Prescription Volume (Rx)",
        base_rx,
        "=B17 + F5*(F7*LN(1+C6) + F8*LN(1+C7) + F9*((C8-B8)*100))",
        "#,##0",
    ),
    ("Projected Net Sales ($)", base_sales, "=C17*F6*(1-C8)", "$#,##0"),
    ("Net Promotional ROI", "=(B18-B16)/B16", "=(C18-C16)/C16", "0.0%"),
]

for offset, (m_name, b_formula, s_formula, fmt) in enumerate(rows_spec, start=13):
    ws[f"A{offset}"] = m_name
    ws[f"B{offset}"] = b_formula
    ws[f"C{offset}"] = s_formula
    ws[f"D{offset}"] = f"=C{offset}-B{offset}"
    ws[f"E{offset}"] = f"=IF(B{offset}=0,0,(C{offset}-B{offset})/ABS(B{offset}))"
    for col_letter in ("B", "C", "D"):
        ws[f"{col_letter}{offset}"].number_format = fmt
    ws[f"E{offset}"].number_format = "+0.0%;-0.0%;0.0%"
    if offset in (17, 18, 19):
        for col_letter in ("A", "B", "C", "D", "E"):
            ws[f"{col_letter}{offset}"].fill = accent_fill
            ws[f"{col_letter}{offset}"].font = bold_font

# TAB 2: Segment_Summary
ws_seg = wb.create_sheet("Segment_Summary")
for r_idx, row in enumerate(dataframe_to_rows(seg_summary, index=False, header=True), start=1):
    for c_idx, val in enumerate(row, start=1):
        cell = ws_seg.cell(row=r_idx, column=c_idx, value=val)
        if r_idx == 1:
            cell.fill = header_fill
            cell.font = header_font

# TAB 3: Model_Coefficients
ws_coef = wb.create_sheet("Model_Coefficients")
for r_idx, row in enumerate(dataframe_to_rows(coef_df, index=False, header=True), start=1):
    for c_idx, val in enumerate(row, start=1):
        cell = ws_coef.cell(row=r_idx, column=c_idx, value=val)
        if r_idx == 1:
            cell.fill = header_fill
            cell.font = header_font

# Auto-fit columns across all sheets
for sheet in wb.worksheets:
    for col in sheet.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=12)
        sheet.column_dimensions[col[0].column_letter].width = min(max_len + 5, 42)
        for c in col:
            if c.value is not None:
                c.border = thin_border

wb.save(OUT_XLSX)
print(f"Saved interactive Excel simulator: {OUT_XLSX}")