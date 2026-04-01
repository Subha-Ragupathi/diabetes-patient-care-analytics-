# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Gold Layer Aggregations
# MAGIC
# MAGIC Pre-aggregated tables for Power BI dashboard. Each table maps to a dashboard page.

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

df = spark.table("diabetes_silver.patient_encounters_clean")
print(f"silver records: {df.count()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Patient Demographics Summary

# COMMAND ----------

demo_summary = df.groupBy("age_group", "gender", "diabetes_type", "bmi_category", "race") \
    .agg(
        F.count("*").alias("patient_count"),
        F.round(F.avg("age"), 1).alias("avg_age"),
        F.round(F.avg("bmi"), 1).alias("avg_bmi"),
        F.round(F.avg("hba1c"), 1).alias("avg_hba1c"),
        F.round(F.avg("years_with_diabetes"), 1).alias("avg_years_diabetes"),
        F.round(F.avg("readmitted_30day") * 100, 1).alias("readmission_rate"),
        F.round(F.avg("total_charges"), 0).alias("avg_total_charges")
    )

demo_summary.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_gold.patient_demographics_summary")

print(f"demographics summary: {demo_summary.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Clinical Outcomes

# COMMAND ----------

clinical = df.groupBy("glycemic_control", "diabetes_type", "primary_medication") \
    .agg(
        F.count("*").alias("patient_count"),
        F.round(F.avg("hba1c"), 2).alias("avg_hba1c"),
        F.round(F.avg("fasting_glucose"), 0).alias("avg_glucose"),
        F.round(F.avg("bp_systolic"), 0).alias("avg_bp_sys"),
        F.round(F.avg("cholesterol_total"), 0).alias("avg_cholesterol"),
        F.round(F.avg("num_comorbidities"), 1).alias("avg_comorbidities"),
        F.sum("has_hypertension").alias("hypertension_count"),
        F.sum("has_kidney_disease").alias("kidney_disease_count"),
        F.sum("has_retinopathy").alias("retinopathy_count"),
        F.sum("has_neuropathy").alias("neuropathy_count"),
        F.sum("has_cardiovascular").alias("cardiovascular_count"),
        F.round(F.avg("readmitted_30day") * 100, 1).alias("readmission_rate")
    )

clinical.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_gold.clinical_outcomes")

print(f"clinical outcomes: {clinical.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Readmission Analysis

# COMMAND ----------

readmission = df.groupBy(
    "age_group", "gender", "diabetes_type", "admission_type",
    "discharge_disposition", "glycemic_control", "comorbidity_risk",
    "is_high_utilizer", "los_category"
).agg(
    F.count("*").alias("patient_count"),
    F.sum("readmitted_30day").alias("readmitted_count"),
    F.round(F.avg("readmitted_30day") * 100, 1).alias("readmission_rate"),
    F.round(F.avg("length_of_stay"), 1).alias("avg_los"),
    F.round(F.avg("total_charges"), 0).alias("avg_charges"),
    F.round(F.avg("num_emergency_prev_year"), 1).alias("avg_prior_ed_visits"),
    F.round(F.avg("hba1c"), 1).alias("avg_hba1c")
)

readmission.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_gold.readmission_analysis")

print(f"readmission analysis: {readmission.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Cost Analysis

# COMMAND ----------

cost_analysis = df.groupBy(
    "admission_type", "diabetes_type", "age_group", "glycemic_control",
    "comorbidity_risk", "los_category", "admission_year", "admission_quarter"
).agg(
    F.count("*").alias("patient_count"),
    F.round(F.avg("total_charges"), 0).alias("avg_total_charges"),
    F.round(F.sum("total_charges"), 0).alias("total_charges_sum"),
    F.round(F.avg("medication_cost"), 0).alias("avg_medication_cost"),
    F.round(F.avg("lab_cost"), 0).alias("avg_lab_cost"),
    F.round(F.avg("procedure_cost"), 0).alias("avg_procedure_cost"),
    F.round(F.avg("room_cost"), 0).alias("avg_room_cost"),
    F.round(F.avg("cost_per_day"), 0).alias("avg_cost_per_day"),
    F.round(F.avg("length_of_stay"), 1).alias("avg_los"),
    F.round(F.avg("readmitted_30day") * 100, 1).alias("readmission_rate")
)

cost_analysis.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_gold.cost_analysis")

print(f"cost analysis: {cost_analysis.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Monthly Trends

# COMMAND ----------

monthly_trends = df.groupBy("admission_year", "admission_month") \
    .agg(
        F.count("*").alias("admissions"),
        F.round(F.avg("hba1c"), 2).alias("avg_hba1c"),
        F.round(F.avg("readmitted_30day") * 100, 1).alias("readmission_rate"),
        F.round(F.avg("total_charges"), 0).alias("avg_charges"),
        F.round(F.avg("length_of_stay"), 1).alias("avg_los"),
        F.sum("readmitted_30day").alias("readmission_count")
    ) \
    .orderBy("admission_year", "admission_month")

monthly_trends.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_gold.monthly_trends")

print(f"monthly trends: {monthly_trends.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. KPI Summary (single row for card visuals)

# COMMAND ----------

kpi = df.agg(
    F.count("*").alias("total_patients"),
    F.round(F.avg("age"), 0).alias("avg_age"),
    F.round(F.avg("hba1c"), 1).alias("avg_hba1c"),
    F.round(F.avg("readmitted_30day") * 100, 1).alias("readmission_rate_pct"),
    F.round(F.avg("total_charges"), 0).alias("avg_total_charges"),
    F.round(F.avg("length_of_stay"), 1).alias("avg_length_of_stay"),
    F.round(F.avg("num_comorbidities"), 1).alias("avg_comorbidities"),
    F.countDistinct("primary_medication").alias("unique_medications"),
    F.sum(F.when(F.col("glycemic_control") == "Well Controlled", 1).otherwise(0)).alias("well_controlled_count"),
    F.sum(F.when(F.col("glycemic_control") == "Very Poor", 1).otherwise(0)).alias("very_poor_control_count")
)

kpi.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_gold.kpi_summary")

display(kpi)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Quick Validation

# COMMAND ----------

# MAGIC %sql
# MAGIC -- make sure all gold tables exist and have data
# MAGIC SELECT 'patient_demographics_summary' as tbl, COUNT(*) as rows FROM diabetes_gold.patient_demographics_summary
# MAGIC UNION ALL
# MAGIC SELECT 'clinical_outcomes', COUNT(*) FROM diabetes_gold.clinical_outcomes
# MAGIC UNION ALL
# MAGIC SELECT 'readmission_analysis', COUNT(*) FROM diabetes_gold.readmission_analysis
# MAGIC UNION ALL
# MAGIC SELECT 'cost_analysis', COUNT(*) FROM diabetes_gold.cost_analysis
# MAGIC UNION ALL
# MAGIC SELECT 'monthly_trends', COUNT(*) FROM diabetes_gold.monthly_trends
# MAGIC UNION ALL
# MAGIC SELECT 'kpi_summary', COUNT(*) FROM diabetes_gold.kpi_summary

# COMMAND ----------

print("all gold tables created -- ready for Power BI")
