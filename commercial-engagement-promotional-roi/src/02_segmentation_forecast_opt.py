
import os
import warnings
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression

warnings.filterwarnings("ignore")

# --------------------------------------------------
# 1. PATHS AND CONFIGURATION
# --------------------------------------------------

INPUT_FILE = "data/cleaned_pharma_commercial.csv"
OUTPUT_DIR = "outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# 2. LOAD CLEANED DATA
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

df["month"] = pd.to_datetime(df["month"])

print("Dataset loaded:", df.shape)

# --------------------------------------------------
# 3. TERRITORY SEGMENTATION
# --------------------------------------------------

print("\nStarting Territory Segmentation...")

territory_data = df.groupby(
    ["territory_id", "region", "hcp_tier"]
).agg(
    avg_rep_calls=("rep_calls", "mean"),
    avg_digital_spend=("digital_spend_usd", "mean"),
    avg_discount=("discount_pct", "mean"),
    avg_competitor_share=("competitor_share", "mean"),
    avg_rx_volume=("rx_volume", "mean"),
    avg_net_sales=("net_sales_usd", "mean")
).reset_index()

features = [
    "avg_rep_calls",
    "avg_digital_spend",
    "avg_discount",
    "avg_competitor_share",
    "avg_rx_volume",
    "avg_net_sales"
]

scaler = StandardScaler()

X_scaled = scaler.fit_transform(territory_data[features])

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

territory_data["segment"] = (
    kmeans.fit_predict(X_scaled) + 1
)

territory_data.to_csv(
    f"{OUTPUT_DIR}/territory_segmentation.csv",
    index=False
)

print("Territory segmentation completed.")

# --------------------------------------------------
# 4. SEGMENT PERFORMANCE SUMMARY
# --------------------------------------------------

segment_summary = territory_data.groupby("segment").agg(
    territory_count=("territory_id", "count"),
    avg_sales=("avg_net_sales", "mean"),
    avg_rx_volume=("avg_rx_volume", "mean"),
    avg_rep_calls=("avg_rep_calls", "mean"),
    avg_digital_spend=("avg_digital_spend", "mean")
).reset_index()

segment_summary.to_csv(
    f"{OUTPUT_DIR}/segment_performance_summary.csv",
    index=False
)

# --------------------------------------------------
# 5. REGIONAL SALES FORECASTING
# --------------------------------------------------

print("\nStarting Regional Sales Forecasting...")

monthly_sales = df.groupby(
    ["month", "region"]
)["net_sales_usd"].sum().reset_index()

forecast_results = []

for region in monthly_sales["region"].unique():

    region_data = monthly_sales[
        monthly_sales["region"] == region
    ].sort_values("month").copy()

    region_data["time_index"] = np.arange(
        len(region_data)
    )

    X = region_data[["time_index"]]
    y = region_data["net_sales_usd"]

    model = LinearRegression()
    model.fit(X, y)

    future_indices = np.arange(
        len(region_data),
        len(region_data) + 3
    ).reshape(-1, 1)

    predictions = model.predict(future_indices)

    future_months = pd.date_range(
        start=region_data["month"].max()
        + pd.offsets.MonthBegin(1),
        periods=3,
        freq="MS"
    )

    for month, prediction in zip(
        future_months, predictions
    ):
        forecast_results.append({
            "region": region,
            "month": month,
            "forecast_net_sales_usd": max(
                0, round(float(prediction), 2)
            )
        })

forecast_df = pd.DataFrame(forecast_results)

forecast_df.to_csv(
    f"{OUTPUT_DIR}/regional_sales_forecast.csv",
    index=False
)

print("Regional forecasting completed.")

# --------------------------------------------------
# 6. DIGITAL BUDGET OPTIMIZATION
# --------------------------------------------------

print("\nStarting Digital Budget Optimization...")

regional_performance = df.groupby("region").agg(
    total_sales=("net_sales_usd", "sum"),
    total_digital_spend=("digital_spend_usd", "sum")
).reset_index()

regional_performance["historical_sales_per_digital_dollar"] = (
    regional_performance["total_sales"]
    / regional_performance["total_digital_spend"].replace(0, np.nan)
)

regional_performance[
    "historical_sales_per_digital_dollar"
] = regional_performance[
    "historical_sales_per_digital_dollar"
].fillna(0)

total_budget = df["digital_spend_usd"].sum()

efficiency_total = regional_performance[
    "historical_sales_per_digital_dollar"
].sum()

if efficiency_total > 0:
    regional_performance["recommended_budget"] = (
        regional_performance[
            "historical_sales_per_digital_dollar"
        ] / efficiency_total
    ) * total_budget
else:
    regional_performance["recommended_budget"] = (
        total_budget / len(regional_performance)
    )

regional_performance.to_csv(
    f"{OUTPUT_DIR}/regional_budget_allocation.csv",
    index=False
)

print("Budget allocation completed.")

# --------------------------------------------------
# 7. FINAL SUMMARY
# --------------------------------------------------

print("\n--------------------------------")
print("COMMERCIAL ANALYTICS SUMMARY")
print("--------------------------------")

print("\nTerritory Segments:")
print(segment_summary.to_string(index=False))

print("\nRegional Sales Forecast:")
print(forecast_df.to_string(index=False))

print("\nRecommended Regional Budget:")
print(
    regional_performance[
        ["region", "recommended_budget"]
    ].to_string(index=False)
)

print("\n--------------------------------")
print("SCRIPT 02 COMPLETED SUCCESSFULLY")
print("--------------------------------")

print("\nGenerated files:")

for file in os.listdir(OUTPUT_DIR):
    print("-", file)
