# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Exploratory Data Analysis
# MAGIC
# MAGIC Quick look at distributions, correlations, and patterns in the diabetes patient data.

# COMMAND ----------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (10, 6)

# COMMAND ----------

df = spark.table("diabetes_bronze.patient_encounters").toPandas()
print(f"loaded {len(df)} records")
df.head()

# COMMAND ----------

df.info()

# COMMAND ----------

df.describe()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Demographics

# COMMAND ----------

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# age distribution
axes[0, 0].hist(df["age"], bins=30, color="steelblue", edgecolor="white")
axes[0, 0].set_title("Age Distribution")
axes[0, 0].set_xlabel("Age")
axes[0, 0].axvline(df["age"].mean(), color="red", linestyle="--", label=f'Mean: {df["age"].mean():.0f}')
axes[0, 0].legend()

# gender split
gender_counts = df["gender"].value_counts()
axes[0, 1].bar(gender_counts.index, gender_counts.values, color=["#4C72B0", "#DD8452"])
axes[0, 1].set_title("Gender Distribution")
for i, v in enumerate(gender_counts.values):
    axes[0, 1].text(i, v + 50, str(v), ha="center")

# diabetes type
dtype_counts = df["diabetes_type"].value_counts()
axes[1, 0].bar(dtype_counts.index, dtype_counts.values, color=["#55A868", "#C44E52", "#8172B3"])
axes[1, 0].set_title("Diabetes Type")
for i, v in enumerate(dtype_counts.values):
    axes[1, 0].text(i, v + 50, str(v), ha="center")

# bmi distribution
axes[1, 1].hist(df["bmi"], bins=30, color="coral", edgecolor="white")
axes[1, 1].set_title("BMI Distribution")
axes[1, 1].set_xlabel("BMI")
axes[1, 1].axvline(30, color="red", linestyle="--", label="Obesity threshold (30)")
axes[1, 1].legend()

plt.tight_layout()
plt.show()

# COMMAND ----------

# race breakdown
print(df["race"].value_counts())
print(f"\n% distribution:")
print((df["race"].value_counts(normalize=True) * 100).round(1))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Clinical Measurements

# COMMAND ----------

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# hba1c
axes[0, 0].hist(df["hba1c"], bins=40, color="teal", edgecolor="white")
axes[0, 0].set_title("HbA1c Distribution")
axes[0, 0].axvline(7.0, color="orange", linestyle="--", label="Target (<7.0)")
axes[0, 0].axvline(9.0, color="red", linestyle="--", label="Poor control (>9.0)")
axes[0, 0].legend()

# fasting glucose
axes[0, 1].hist(df["fasting_glucose"], bins=40, color="mediumpurple", edgecolor="white")
axes[0, 1].set_title("Fasting Glucose")
axes[0, 1].axvline(126, color="red", linestyle="--", label="Diabetic threshold")
axes[0, 1].legend()

# blood pressure
axes[1, 0].scatter(df["bp_systolic"], df["bp_diastolic"], alpha=0.1, s=5, color="steelblue")
axes[1, 0].set_title("Blood Pressure (Sys vs Dia)")
axes[1, 0].set_xlabel("Systolic")
axes[1, 0].set_ylabel("Diastolic")

# cholesterol
axes[1, 1].hist(df["cholesterol_total"], bins=30, color="goldenrod", edgecolor="white")
axes[1, 1].set_title("Total Cholesterol")
axes[1, 1].axvline(200, color="orange", linestyle="--", label="Borderline")
axes[1, 1].axvline(240, color="red", linestyle="--", label="High")
axes[1, 1].legend()

plt.tight_layout()
plt.show()

# COMMAND ----------

# hba1c by diabetes type
print("HbA1c by diabetes type:")
print(df.groupby("diabetes_type")["hba1c"].agg(["mean", "median", "std"]).round(2))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Comorbidities

# COMMAND ----------

comorbidity_cols = ["has_hypertension", "has_kidney_disease", "has_retinopathy",
                    "has_neuropathy", "has_cardiovascular"]

# prevalence
prevalence = df[comorbidity_cols].mean().sort_values(ascending=True)
labels = [c.replace("has_", "").replace("_", " ").title() for c in prevalence.index]

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(labels, prevalence.values * 100, color="steelblue")
ax.set_xlabel("Prevalence (%)")
ax.set_title("Comorbidity Prevalence in Diabetes Patients")
for bar, val in zip(bars, prevalence.values):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
            f"{val:.1%}", va="center")
plt.tight_layout()
plt.show()

# COMMAND ----------

# comorbidity count distribution
print("Number of comorbidities distribution:")
print(df["num_comorbidities"].value_counts().sort_index())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Readmission Analysis

# COMMAND ----------

readmit_rate = df["readmitted_30day"].mean()
print(f"overall 30-day readmission rate: {readmit_rate:.1%}")

# COMMAND ----------

# readmission by key factors
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# by admission type
readmit_by_admit = df.groupby("admission_type")["readmitted_30day"].mean().sort_values()
axes[0, 0].barh(readmit_by_admit.index, readmit_by_admit.values * 100, color="coral")
axes[0, 0].set_title("Readmission Rate by Admission Type")
axes[0, 0].set_xlabel("%")

# by diabetes type
readmit_by_dtype = df.groupby("diabetes_type")["readmitted_30day"].mean().sort_values()
axes[0, 1].barh(readmit_by_dtype.index, readmit_by_dtype.values * 100, color="mediumpurple")
axes[0, 1].set_title("Readmission Rate by Diabetes Type")
axes[0, 1].set_xlabel("%")

# by age group
df["age_group"] = pd.cut(df["age"], bins=[18, 30, 45, 60, 75, 100],
                          labels=["18-30", "31-45", "46-60", "61-75", "76+"])
readmit_by_age = df.groupby("age_group")["readmitted_30day"].mean()
axes[1, 0].bar(readmit_by_age.index.astype(str), readmit_by_age.values * 100, color="teal")
axes[1, 0].set_title("Readmission Rate by Age Group")
axes[1, 0].set_ylabel("%")

# by num comorbidities
readmit_by_comorb = df.groupby("num_comorbidities")["readmitted_30day"].mean()
axes[1, 1].bar(readmit_by_comorb.index, readmit_by_comorb.values * 100, color="goldenrod")
axes[1, 1].set_title("Readmission Rate by # Comorbidities")
axes[1, 1].set_xlabel("Number of Comorbidities")
axes[1, 1].set_ylabel("%")

plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cost Analysis

# COMMAND ----------

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# total charges distribution
axes[0].hist(df["total_charges"], bins=50, color="steelblue", edgecolor="white")
axes[0].set_title("Total Charges Distribution")
axes[0].set_xlabel("Total Charges ($)")
axes[0].axvline(df["total_charges"].mean(), color="red", linestyle="--",
                label=f'Mean: ${df["total_charges"].mean():,.0f}')
axes[0].axvline(df["total_charges"].median(), color="orange", linestyle="--",
                label=f'Median: ${df["total_charges"].median():,.0f}')
axes[0].legend()

# cost breakdown
cost_cols = ["medication_cost", "lab_cost", "procedure_cost", "room_cost"]
avg_costs = df[cost_cols].mean()
axes[1].pie(avg_costs, labels=["Medication", "Lab", "Procedure", "Room & Board"],
            autopct="%1.1f%%", colors=["#4C72B0", "#DD8452", "#55A868", "#C44E52"])
axes[1].set_title("Average Cost Breakdown")

plt.tight_layout()
plt.show()

# COMMAND ----------

# cost by admission type
print("Average total charges by admission type:")
print(df.groupby("admission_type")["total_charges"].agg(["mean", "median"]).round(0))

# COMMAND ----------

# LOS vs total charges -- expecting strong correlation
plt.figure(figsize=(10, 6))
plt.scatter(df["length_of_stay"], df["total_charges"], alpha=0.15, s=8, color="steelblue")
plt.xlabel("Length of Stay (days)")
plt.ylabel("Total Charges ($)")
plt.title("Length of Stay vs Total Charges")

# add trend line
z = np.polyfit(df["length_of_stay"], df["total_charges"], 1)
p = np.poly1d(z)
x_line = np.linspace(df["length_of_stay"].min(), df["length_of_stay"].max(), 100)
plt.plot(x_line, p(x_line), "r--", linewidth=2, label=f"Trend (slope: ${z[0]:,.0f}/day)")
plt.legend()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Correlation Heatmap

# COMMAND ----------

numeric_cols = ["age", "bmi", "hba1c", "fasting_glucose", "bp_systolic", "bp_diastolic",
                "cholesterol_total", "ldl", "hdl", "triglycerides", "num_comorbidities",
                "num_medications", "length_of_stay", "total_charges", "num_emergency_prev_year",
                "readmitted_30day"]

corr_matrix = df[numeric_cols].corr()

plt.figure(figsize=(14, 10))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
            center=0, vmin=-1, vmax=1, square=True, linewidths=0.5)
plt.title("Correlation Matrix — Key Numeric Features")
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Medication Patterns

# COMMAND ----------

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# medication frequency
med_counts = df["primary_medication"].value_counts()
axes[0].barh(med_counts.index, med_counts.values, color="teal")
axes[0].set_title("Primary Medication Distribution")

# avg hba1c by medication
hba1c_by_med = df.groupby("primary_medication")["hba1c"].mean().sort_values()
axes[1].barh(hba1c_by_med.index, hba1c_by_med.values, color="coral")
axes[1].set_title("Average HbA1c by Primary Medication")
axes[1].axvline(7.0, color="green", linestyle="--", label="Target")
axes[1].legend()

plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Time Trends
# MAGIC
# MAGIC Let's see if there's any pattern in admissions over time.

# COMMAND ----------

df["admission_month"] = pd.to_datetime(df["admission_date"]).dt.to_period("M")
monthly = df.groupby("admission_month").agg(
    admissions=("patient_id", "count"),
    avg_hba1c=("hba1c", "mean"),
    readmit_rate=("readmitted_30day", "mean"),
    avg_cost=("total_charges", "mean")
).reset_index()

monthly["admission_month"] = monthly["admission_month"].astype(str)

fig, axes = plt.subplots(2, 1, figsize=(14, 8))

axes[0].plot(monthly["admission_month"], monthly["admissions"], marker="o", markersize=3, color="steelblue")
axes[0].set_title("Monthly Admissions")
axes[0].set_ylabel("Count")
axes[0].tick_params(axis="x", rotation=45)
# thin out x labels
for i, label in enumerate(axes[0].xaxis.get_ticklabels()):
    if i % 3 != 0:
        label.set_visible(False)

axes[1].plot(monthly["admission_month"], monthly["readmit_rate"] * 100,
             marker="o", markersize=3, color="coral")
axes[1].set_title("Monthly Readmission Rate")
axes[1].set_ylabel("%")
axes[1].tick_params(axis="x", rotation=45)
for i, label in enumerate(axes[1].xaxis.get_ticklabels()):
    if i % 3 != 0:
        label.set_visible(False)

plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key Takeaways
# MAGIC
# MAGIC - Most patients are Type 2 diabetes (as expected), avg age around 58
# MAGIC - HbA1c distribution is right-skewed — many patients above the 7.0 target
# MAGIC - Hypertension is the most common comorbidity (~40-45%)
# MAGIC - Readmission rate increases with number of comorbidities and emergency admissions
# MAGIC - Strong linear relationship between LOS and total charges
# MAGIC - Room & board is the largest cost component
# MAGIC
# MAGIC Next: data transformation and feature engineering in notebook 03.
