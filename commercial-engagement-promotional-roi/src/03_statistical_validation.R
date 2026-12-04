# ============================================================
# SCRIPT 03: STATISTICAL VALIDATION
# Commercial Engagement & Promotional ROI Analysis
# Main outcome: Prescription Volume (rx_volume)
# ============================================================

cat("\nStarting Script 03: Statistical Validation...\n")

# 1. Project directories ---------------------------------------

project_dir <- getwd()

data_file <- file.path(
  project_dir,
  "data",
  "cleaned_pharma_commercial.csv"
)

output_dir <- file.path(project_dir, "outputs")

if (!file.exists(data_file)) {
  stop("Cleaned dataset not found: ", data_file)
}

if (!dir.exists(output_dir)) {
  dir.create(output_dir, recursive = TRUE)
}

# 2. Load and validate dataset --------------------------------

df <- read.csv(data_file, stringsAsFactors = FALSE)

required_columns <- c(
  "month", "region", "hcp_tier", "territory_id",
  "rep_calls", "rep_spend_usd", "digital_spend_usd",
  "discount_pct", "competitor_share", "rx_volume",
  "net_sales_usd"
)

missing_columns <- setdiff(required_columns, names(df))

if (length(missing_columns) > 0) {
  stop(
    "Missing columns: ",
    paste(missing_columns, collapse = ", ")
  )
}

df$month <- as.Date(df$month)
df$region <- as.factor(df$region)
df$hcp_tier <- as.factor(df$hcp_tier)

# Ensure Script 02 enriched fields exist if Script 03 is run standalone
if (!"total_promo_spend" %in% names(df)) {
  df$total_promo_spend <- as.numeric(df$rep_spend_usd) + as.numeric(df$digital_spend_usd)
}
if (!"promo_roi" %in% names(df)) {
  df$promo_roi <- (as.numeric(df$net_sales_usd) - df$total_promo_spend) / df$total_promo_spend
}
if ("commercial_segment" %in% names(df)) {
  df$commercial_segment <- as.factor(df$commercial_segment)
}

numeric_columns <- c(
  "rep_calls",
  "rep_spend_usd",
  "digital_spend_usd",
  "total_promo_spend",
  "promo_roi",
  "discount_pct",
  "competitor_share",
  "rx_volume",
  "net_sales_usd"
)

for (col in numeric_columns) {
  df[[col]] <- as.numeric(df[[col]])
}

cat("Dataset loaded:", nrow(df), "rows\n")

# 3. Descriptive statistics ------------------------------------

descriptive_stats <- data.frame(
  Variable = numeric_columns,
  Mean = sapply(df[numeric_columns], mean, na.rm = TRUE),
  Median = sapply(df[numeric_columns], median, na.rm = TRUE),
  SD = sapply(df[numeric_columns], sd, na.rm = TRUE),
  Minimum = sapply(df[numeric_columns], min, na.rm = TRUE),
  Maximum = sapply(df[numeric_columns], max, na.rm = TRUE),
  row.names = NULL
)

write.csv(
  descriptive_stats,
  file.path(output_dir, "03_descriptive_statistics.csv"),
  row.names = FALSE
)

# 4. Regional performance summary -----------------------------

regional_summary <- aggregate(
  cbind(
    net_sales_usd,
    rx_volume,
    rep_calls,
    digital_spend_usd,
    total_promo_spend,
    promo_roi
  ) ~ region,
  data = df,
  FUN = function(x) mean(x, na.rm = TRUE)
)

write.csv(
  regional_summary,
  file.path(output_dir, "03_regional_summary.csv"),
  row.names = FALSE
)

# 5. Correlation analysis --------------------------------------

correlation_matrix <- cor(
  df[numeric_columns],
  use = "pairwise.complete.obs",
  method = "pearson"
)

write.csv(
  correlation_matrix,
  file.path(output_dir, "03_correlation_matrix.csv"),
  row.names = TRUE
)

# 6. ANOVA & Tukey HSD: Net sales & ROI across HCP tiers -------

tier_data <- df[
  complete.cases(df[, c("net_sales_usd", "hcp_tier")]),
]

tier_anova <- aov(
  net_sales_usd ~ hcp_tier,
  data = tier_data
)

tier_anova_table <- as.data.frame(summary(tier_anova)[[1]])
tier_anova_table$Effect <- trimws(rownames(tier_anova_table))
rownames(tier_anova_table) <- NULL

write.csv(
  tier_anova_table,
  file.path(output_dir, "03_anova_hcp_tier.csv"),
  row.names = FALSE
)

tier_tukey <- TukeyHSD(tier_anova)
tier_tukey_table <- as.data.frame(tier_tukey$hcp_tier)
tier_tukey_table$Comparison <- rownames(tier_tukey_table)
rownames(tier_tukey_table) <- NULL

write.csv(
  tier_tukey_table,
  file.path(output_dir, "03_tukey_hcp_tier.csv"),
  row.names = FALSE
)

# 7. ANOVA & Tukey HSD: Net sales across regions ---------------

region_data <- df[
  complete.cases(df[, c("net_sales_usd", "region")]),
]

region_anova <- aov(
  net_sales_usd ~ region,
  data = region_data
)

region_anova_table <- as.data.frame(summary(region_anova)[[1]])
region_anova_table$Effect <- trimws(rownames(region_anova_table))
rownames(region_anova_table) <- NULL

write.csv(
  region_anova_table,
  file.path(output_dir, "03_anova_region.csv"),
  row.names = FALSE
)

region_tukey <- TukeyHSD(region_anova)
region_tukey_table <- as.data.frame(region_tukey$region)
region_tukey_table$Comparison <- rownames(region_tukey_table)
rownames(region_tukey_table) <- NULL

write.csv(
  region_tukey_table,
  file.path(output_dir, "03_tukey_region.csv"),
  row.names = FALSE
)

# 8. Channel ROI diagnostic chart (for deck & report) ----------

roi_by_region_tier <- tapply(
  df$promo_roi,
  list(df$hcp_tier, df$region),
  FUN = function(x) mean(x, na.rm = TRUE)
)

png(
  file.path(output_dir, "channel_roi_diagnostics.png"),
  width = 1100,
  height = 650,
  res = 120
)

par(mar = c(5, 5, 4, 8), xpd = TRUE)
barplot(
  roi_by_region_tier,
  beside = TRUE,
  col = c("#1B4F72", "#2E86C1", "#7FB3D5"),
  main = "Average Promotional ROI by Region and HCP Tier",
  xlab = "Region",
  ylab = "Mean Promotional ROI"
)
legend(
  "topright",
  inset = c(-0.24, 0),
  legend = rownames(roi_by_region_tier),
  fill = c("#1B4F72", "#2E86C1", "#7FB3D5"),
  bty = "n",
  cex = 0.85
)
dev.off()

# 9. Prepare & fit prescription-volume regression --------------
# Includes log1p promotional terms to capture diminishing returns
# while deliberately excluding net_sales_usd to prevent leakage.

regression_columns <- c(
  "rx_volume",
  "rep_calls",
  "digital_spend_usd",
  "discount_pct",
  "competitor_share",
  "region",
  "hcp_tier"
)

model_data <- df[
  complete.cases(df[, regression_columns]),
]
model_data$log_rep_calls <- log1p(model_data$rep_calls)
model_data$log_digital_spend <- log1p(model_data$digital_spend_usd / 100)

cat(
  "Rows used in prescription-volume regression:",
  nrow(model_data), "\n"
)

rx_model <- lm(
  rx_volume ~
    log_rep_calls +
    log_digital_spend +
    discount_pct +
    competitor_share +
    region +
    hcp_tier,
  data = model_data
)

rx_model_summary <- summary(rx_model)

rx_coefficients <- as.data.frame(rx_model_summary$coefficients)
rx_coefficients$Variable <- rownames(rx_coefficients)
rownames(rx_coefficients) <- NULL
names(rx_coefficients) <- c(
  "Estimate",
  "Std_Error",
  "t_value",
  "p_value",
  "Variable"
)

write.csv(
  rx_coefficients,
  file.path(output_dir, "03_rx_regression_coefficients.csv"),
  row.names = FALSE
)

# 10. Regression model performance & residual normality -------

rx_fstat <- rx_model_summary$fstatistic

rx_model_metrics <- data.frame(
  Metric = c(
    "Observations",
    "R_squared",
    "Adjusted_R_squared",
    "Residual_Standard_Error",
    "F_statistic",
    "Model_p_value"
  ),
  Value = c(
    nobs(rx_model),
    rx_model_summary$r.squared,
    rx_model_summary$adj.r.squared,
    rx_model_summary$sigma,
    unname(rx_fstat[1]),
    pf(
      rx_fstat[1],
      rx_fstat[2],
      rx_fstat[3],
      lower.tail = FALSE
    )
  )
)

write.csv(
  rx_model_metrics,
  file.path(output_dir, "03_rx_regression_model_metrics.csv"),
  row.names = FALSE
)

rx_residuals <- residuals(rx_model)
set.seed(42)
residual_sample <- if (length(rx_residuals) > 5000) {
  sample(rx_residuals, 5000)
} else {
  rx_residuals
}

shapiro_result <- shapiro.test(residual_sample)

normality_results <- data.frame(
  Test = "Shapiro-Wilk",
  Statistic = unname(shapiro_result$statistic),
  P_value = shapiro_result$p.value,
  Sample_size = length(residual_sample)
)

write.csv(
  normality_results,
  file.path(output_dir, "03_rx_residual_normality.csv"),
  row.names = FALSE
)

png(
  file.path(output_dir, "03_rx_regression_diagnostics.png"),
  width = 1200,
  height = 1000
)
par(mfrow = c(2, 2))
plot(rx_model)
dev.off()

# 11. Sales formula & target leakage validation note -----------

sales_formula_validation <- data.frame(
  Description = c(
    "Sales generation formula",
    "Prescription volume is directly used in sales calculation",
    "Discount percentage is directly used in sales calculation",
    "Sales regression with these variables is not independent prediction"
  ),
  Result = c(
    "rx_volume * 145 * (1 - discount_pct / 100)",
    "Yes",
    "Yes",
    "Yes"
  )
)

write.csv(
  sales_formula_validation,
  file.path(output_dir, "03_sales_formula_validation.csv"),
  row.names = FALSE
)

# 12. Generate statistical validation report ------------------

report_file <- file.path(
  output_dir,
  "03_statistical_validation_report.txt"
)

report_lines <- c(
  "COMMERCIAL ENGAGEMENT & PROMOTIONAL ROI ANALYSIS",
  "SCRIPT 03: STATISTICAL VALIDATION",
  "================================================",
  "",
  paste("Dataset rows:", nrow(df)),
  paste("Dataset columns:", ncol(df)),
  paste("Regression observations:", nobs(rx_model)),
  "",
  "ANOVA: NET SALES ACROSS HCP TIERS",
  capture.output(summary(tier_anova)),
  "",
  "TUKEY HSD: HCP TIER COMPARISONS",
  capture.output(tier_tukey),
  "",
  "ANOVA: NET SALES ACROSS REGIONS",
  capture.output(summary(region_anova)),
  "",
  "TUKEY HSD: REGIONAL COMPARISONS",
  capture.output(region_tukey),
  "",
  "MULTIPLE LINEAR REGRESSION: PRESCRIPTION VOLUME",
  capture.output(summary(rx_model)),
  "",
  "SHAPIRO-WILK RESIDUAL NORMALITY TEST",
  capture.output(shapiro_result),
  "",
  "SALES FORMULA AND TARGET LEAKAGE NOTE",
  "Net sales was generated in Script 01 using prescription",
  "volume and discount percentage.",
  "Therefore, a sales regression using these variables",
  "does not represent independent predictive validation.",
  "",
  "The regression uses prescription volume as the outcome",
  "with diminishing-returns log promotional terms and",
  "commercial predictors.",
  "",
  "Interpretation:",
  "Results describe statistical associations in a",
  "synthetic dataset. They do not establish causality."
)

writeLines(report_lines, report_file)

cat("\n============================================\n")
cat("SCRIPT 03 COMPLETED SUCCESSFULLY\n")
cat("============================================\n")
cat("\nPrescription-volume regression R-squared:", round(rx_model_summary$r.squared, 4), "\n")
cat("Adjusted R-squared:", round(rx_model_summary$adj.r.squared, 4), "\n")
cat("\nAll statistical outputs saved in:\n")
cat(output_dir, "\n")