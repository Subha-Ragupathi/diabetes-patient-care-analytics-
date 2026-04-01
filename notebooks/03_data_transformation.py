# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Data Cleaning & Feature Engineering
# MAGIC
# MAGIC Transform Bronze data into Silver layer with cleaned features ready for modeling.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import StringType, IntegerType, DoubleType

# COMMAND ----------

df = spark.table("diabetes_bronze.patient_encounters")
print(f"records loaded: {df.count()}")

# COMMAND ----------

# check for nulls first
from pyspark.sql.functions import col, sum as spark_sum

null_counts = df.select([spark_sum(col(c).isNull().cast("int")).alias(c) for c in df.columns])
display(null_counts)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Feature Engineering

# COMMAND ----------

# age buckets
df_silver = df.withColumn(
    "age_group",
    F.when(F.col("age") < 30, "18-29")
     .when(F.col("age") < 45, "30-44")
     .when(F.col("age") < 60, "45-59")
     .when(F.col("age") < 75, "60-74")
     .otherwise("75+")
)

# bmi category (WHO classification)
df_silver = df_silver.withColumn(
    "bmi_category",
    F.when(F.col("bmi") < 18.5, "Underweight")
     .when(F.col("bmi") < 25.0, "Normal")
     .when(F.col("bmi") < 30.0, "Overweight")
     .when(F.col("bmi") < 35.0, "Obese Class I")
     .when(F.col("bmi") < 40.0, "Obese Class II")
     .otherwise("Obese Class III")
)

# hba1c control level
df_silver = df_silver.withColumn(
    "glycemic_control",
    F.when(F.col("hba1c") < 7.0, "Well Controlled")
     .when(F.col("hba1c") < 8.0, "Moderate")
     .when(F.col("hba1c") < 9.0, "Poor")
     .otherwise("Very Poor")
)

# blood pressure category
df_silver = df_silver.withColumn(
    "bp_category",
    F.when(F.col("bp_systolic") < 120, "Normal")
     .when(F.col("bp_systolic") < 130, "Elevated")
     .when(F.col("bp_systolic") < 140, "High Stage 1")
     .otherwise("High Stage 2")
)

print("categorical features created")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Derived Metrics

# COMMAND ----------

# cost per day
df_silver = df_silver.withColumn(
    "cost_per_day",
    F.round(F.col("total_charges") / F.col("length_of_stay"), 2)
)

# total prior year visits
df_silver = df_silver.withColumn(
    "total_prev_year_visits",
    F.col("num_outpatient_prev_year") + F.col("num_emergency_prev_year") + F.col("num_inpatient_prev_year")
)

# high utilizer flag (>= 3 ED visits or >= 2 inpatient in prev year)
df_silver = df_silver.withColumn(
    "is_high_utilizer",
    F.when(
        (F.col("num_emergency_prev_year") >= 3) | (F.col("num_inpatient_prev_year") >= 2), 1
    ).otherwise(0)
)

# comorbidity risk tier
df_silver = df_silver.withColumn(
    "comorbidity_risk",
    F.when(F.col("num_comorbidities") == 0, "Low")
     .when(F.col("num_comorbidities") <= 2, "Medium")
     .otherwise("High")
)

# admission year and quarter for time analysis
df_silver = df_silver.withColumn("admission_year", F.year("admission_date"))
df_silver = df_silver.withColumn("admission_quarter", F.quarter("admission_date"))
df_silver = df_silver.withColumn("admission_month", F.month("admission_date"))

# LOS category
df_silver = df_silver.withColumn(
    "los_category",
    F.when(F.col("length_of_stay") <= 2, "Short (1-2)")
     .when(F.col("length_of_stay") <= 5, "Medium (3-5)")
     .when(F.col("length_of_stay") <= 10, "Long (6-10)")
     .otherwise("Extended (10+)")
)

# COMMAND ----------

# see what we've got now
print(f"total columns: {len(df_silver.columns)}")
df_silver.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Data Quality Checks

# COMMAND ----------

# check for any weird values
print("--- hba1c range check ---")
df_silver.select(F.min("hba1c"), F.max("hba1c"), F.avg("hba1c")).show()

print("--- age range check ---")
df_silver.select(F.min("age"), F.max("age")).show()

print("--- negative costs? ---")
neg_costs = df_silver.filter(F.col("total_charges") < 0).count()
print(f"records with negative costs: {neg_costs}")

print("--- LOS sanity ---")
df_silver.select(F.min("length_of_stay"), F.max("length_of_stay"), F.avg("length_of_stay")).show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Verify New Features

# COMMAND ----------

# distribution of new categorical features
display(df_silver.groupBy("age_group").count().orderBy("age_group"))

# COMMAND ----------

display(df_silver.groupBy("bmi_category").count().orderBy("count"))

# COMMAND ----------

display(df_silver.groupBy("glycemic_control").count().orderBy("count"))

# COMMAND ----------

# readmission rate by glycemic control -- this should show a clear pattern
display(
    df_silver.groupBy("glycemic_control")
    .agg(
        F.count("*").alias("patient_count"),
        F.round(F.avg("readmitted_30day") * 100, 1).alias("readmission_rate_pct"),
        F.round(F.avg("total_charges"), 0).alias("avg_charges")
    )
    .orderBy("glycemic_control")
)

# COMMAND ----------

# high utilizer stats
print("high utilizer breakdown:")
display(
    df_silver.groupBy("is_high_utilizer")
    .agg(
        F.count("*").alias("count"),
        F.round(F.avg("readmitted_30day") * 100, 1).alias("readmit_pct"),
        F.round(F.avg("total_charges"), 0).alias("avg_cost")
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Save Silver Table

# COMMAND ----------

df_silver.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_silver.patient_encounters_clean")

print("silver table saved")

# COMMAND ----------

# row count check
silver_count = spark.table("diabetes_silver.patient_encounters_clean").count()
print(f"silver table records: {silver_count}")
