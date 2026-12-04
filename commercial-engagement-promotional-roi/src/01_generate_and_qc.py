import os
import numpy as np
import pandas as pd

os.makedirs("data", exist_ok=True)
np.random.seed(42)

months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
regions = ["North", "South", "East", "West"]
hcp_tiers = ["Tier 1 - High Volume", "Tier 2 - Growth", "Tier 3 - Emerging"]

rows = []
for m_idx, month in enumerate(months):
    seasonality = 1.0 + 0.08 * np.sin(2 * np.pi * m_idx / 12)
    trend = 1.0 + 0.012 * m_idx
    for region in regions:
        reg_mult = {"North": 1.15, "South": 1.25, "East": 0.90, "West": 1.05}[region]
        for tier in hcp_tiers:
            tier_base = {"Tier 1 - High Volume": 420, "Tier 2 - Growth": 240, "Tier 3 - Emerging": 110}[tier]
            for territory_id in range(1, 16):
                rep_calls = np.random.poisson(18 if "Tier 1" in tier else (12 if "Tier 2" in tier else 6))
                digital_spend = np.round(np.random.uniform(800, 3500), 2)
                rep_spend = rep_calls * 85.0
                discount_pct = np.round(np.random.uniform(2.0, 14.0), 2)
                comp_share = np.round(np.random.uniform(0.18, 0.45), 3)

                rep_lift = 14.5 * np.log1p(rep_calls) * (1.25 if "Tier 2" in tier else 1.0)
                dig_lift = 11.0 * np.log1p(digital_spend / 100.0) * (1.30 if "Tier 3" in tier else 1.0)
                price_effect = 1.0 + 0.008 * discount_pct
                comp_drag = 1.0 - 0.35 * comp_share

                rx_volume = max(
                    10,
                    int((tier_base * reg_mult * seasonality * trend + rep_lift + dig_lift)
                        * price_effect * comp_drag + np.random.normal(0, 18))
                )
                net_sales = np.round(rx_volume * 145.0 * (1 - discount_pct / 100.0), 2)

                rows.append({
                    "month": month.strftime("%Y-%m-%d"),
                    "region": region,
                    "hcp_tier": tier,
                    "territory_id": f"{region[:2].upper()}-{territory_id:02d}",
                    "rep_calls": rep_calls,
                    "rep_spend_usd": rep_spend,
                    "digital_spend_usd": digital_spend,
                    "discount_pct": discount_pct,
                    "competitor_share": comp_share,
                    "rx_volume": rx_volume,
                    "net_sales_usd": net_sales
                })

df_raw = pd.DataFrame(rows)

# Inject realistic data flaws for QC demonstration
df_raw.loc[15:35, "rep_calls"] = np.nan
df_raw.loc[100:108, "net_sales_usd"] = np.nan
df_raw.loc[200:215, "region"] = "south "
df_raw.loc[300:303, "digital_spend_usd"] = -500.0
df_raw = pd.concat([df_raw, df_raw.iloc[50:65]], ignore_index=True)

df_raw.to_csv("data/raw_pharma_commercial.csv", index=False)

# Automated QC Pipeline
qc_log = [f"- **Initial Raw Row Count:** {len(df_raw)}"]

dup_count = df_raw.duplicated().sum()
df_clean = df_raw.drop_duplicates().copy()
qc_log.append(f"- **Exact Duplicates Removed:** {dup_count}")

dirty_regions = (df_clean["region"] != df_clean["region"].str.strip().str.title()).sum()
df_clean["region"] = df_clean["region"].str.strip().str.title()
qc_log.append(f"- **Region Label Standardizations:** {dirty_regions}")

neg_spend = (df_clean["digital_spend_usd"] < 0).sum()
df_clean.loc[df_clean["digital_spend_usd"] < 0, "digital_spend_usd"] = np.nan
qc_log.append(f"- **Negative Spend Anomalies Flagged:** {neg_spend}")

missing_before = df_clean.isna().sum()

for col in ["rep_calls", "digital_spend_usd", "net_sales_usd"]:
    df_clean[col] = df_clean[col].fillna(
        df_clean.groupby(["region", "hcp_tier"])[col].transform("median")
    )

missing_after = df_clean.isna().sum()

imputed_count = int(
    (missing_before - missing_after).clip(lower=0).sum()
)

df_clean["rep_spend_usd"] = df_clean["rep_calls"] * 85.0

qc_log.append(f"- **Missing Values Imputed (Group Median):** {imputed_count}")
qc_log.append(f"  * { {k: v for k, v in missing_before.to_dict().items() if v > 0} }")
qc_log.append(f"- **Final Verified Clean Row Count:** {len(df_clean)}")

df_clean.to_csv("data/cleaned_pharma_commercial.csv", index=False)

with open("data/qc_audit_report.md", "w") as f:
    f.write("# Automated Data Quality Control (QC) Audit Report\n\n" + "\n".join(qc_log) + "\n")

print("QC Complete. Clean dataset saved:", df_clean.shape)