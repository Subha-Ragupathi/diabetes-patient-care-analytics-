# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Synthetic Diabetes Patient Data Generation
# MAGIC
# MAGIC Generates ~12,000 patient records with realistic clinical correlations.
# MAGIC Output goes to the Bronze layer as a Delta table.

# COMMAND ----------

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N = 12000
print(f"generating {N} patient records...")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Demographics

# COMMAND ----------

patient_ids = [f"PAT-{str(i).zfill(6)}" for i in range(1, N + 1)]

age = np.random.normal(58, 15, N).clip(18, 92).astype(int)

gender = np.random.choice(["Male", "Female"], N, p=[0.48, 0.52])

race = np.random.choice(
    ["White", "Black", "Hispanic", "Asian", "Other"],
    N,
    p=[0.58, 0.18, 0.14, 0.06, 0.04]
)

# bmi -- skewed higher for diabetes population
bmi = np.random.normal(31.5, 6.2, N).clip(16, 55).round(1)

# diabetes type depends on age
diabetes_type = []
for a in age:
    if a < 30:
        dt = np.random.choice(["Type 1", "Type 2", "Gestational"], p=[0.55, 0.35, 0.10])
    elif a < 50:
        dt = np.random.choice(["Type 1", "Type 2", "Gestational"], p=[0.12, 0.82, 0.06])
    else:
        dt = np.random.choice(["Type 1", "Type 2"], p=[0.08, 0.92])
    diabetes_type.append(dt)

diabetes_type = np.array(diabetes_type)

# years since diagnosis
years_with_diabetes = np.array([
    max(1, int(np.random.exponential(scale=7)) + np.random.randint(0, 3))
    if dtype == "Type 2"
    else max(1, int(np.random.exponential(scale=10)))
    for dtype in diabetes_type
])
# can't have diabetes longer than you've been alive (minus 5)
years_with_diabetes = np.minimum(years_with_diabetes, age - 5).clip(1)

print(f"age range: {age.min()} - {age.max()}")
print(f"bmi range: {bmi.min()} - {bmi.max()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Clinical Measurements

# COMMAND ----------

# HbA1c -- higher for poorly managed patients
# baseline depends on bmi and years with diabetes
hba1c_base = 6.0 + (bmi - 25) * 0.04 + years_with_diabetes * 0.05
hba1c_noise = np.random.normal(0, 0.8, N)
hba1c = (hba1c_base + hba1c_noise).clip(4.5, 14.0).round(1)

# fasting glucose correlates with hba1c (roughly: hba1c * 28.7 - 46.7, eAG formula)
fasting_glucose = (hba1c * 28.7 - 46.7 + np.random.normal(0, 15, N)).clip(70, 400).astype(int)

# blood pressure -- higher in older patients with higher bmi
bp_sys = (120 + (age - 50) * 0.3 + (bmi - 25) * 0.5 + np.random.normal(0, 12, N)).clip(90, 200).astype(int)
bp_dia = (bp_sys * 0.6 + np.random.normal(0, 6, N)).clip(55, 120).astype(int)

# lipid panel
cholesterol_total = (190 + (bmi - 25) * 2 + np.random.normal(0, 30, N)).clip(120, 350).astype(int)
ldl = (cholesterol_total * 0.6 + np.random.normal(0, 15, N)).clip(50, 250).astype(int)
hdl = np.where(
    gender == "Female",
    (55 - (bmi - 25) * 0.5 + np.random.normal(0, 10, N)).clip(25, 100),
    (45 - (bmi - 25) * 0.5 + np.random.normal(0, 10, N)).clip(20, 95)
).astype(int)
triglycerides = (150 + (bmi - 25) * 5 + np.random.normal(0, 40, N)).clip(50, 500).astype(int)

print("clinical measurements generated")
print(f"hba1c mean: {hba1c.mean():.1f}, glucose mean: {fasting_glucose.mean():.0f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Comorbidities
# MAGIC
# MAGIC Probabilities based on published comorbidity rates for diabetes patients.

# COMMAND ----------

# comorbidities -- probability increases with age, bmi, hba1c
def comorbidity_prob(base_prob, age, bmi, hba1c):
    """calculate probability of a comorbidity based on risk factors"""
    prob = base_prob + (age - 50) * 0.003 + (bmi - 30) * 0.005 + (hba1c - 7) * 0.02
    return np.clip(prob, 0.02, 0.85)

has_hypertension = np.random.binomial(1, comorbidity_prob(0.40, age, bmi, hba1c))
has_kidney_disease = np.random.binomial(1, comorbidity_prob(0.15, age, bmi, hba1c))
has_retinopathy = np.random.binomial(1, comorbidity_prob(0.12, age, bmi, hba1c))
has_neuropathy = np.random.binomial(1, comorbidity_prob(0.18, age, bmi, hba1c))
has_cardiovascular = np.random.binomial(1, comorbidity_prob(0.22, age, bmi, hba1c))

num_comorbidities = (has_hypertension + has_kidney_disease + has_retinopathy +
                     has_neuropathy + has_cardiovascular)

print(f"avg comorbidities per patient: {num_comorbidities.mean():.2f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Medications

# COMMAND ----------

# primary medication depends on diabetes type and severity
medications_list = ["Metformin", "Insulin", "Sulfonylurea", "DPP-4 Inhibitor",
                    "GLP-1 Agonist", "SGLT2 Inhibitor"]

primary_medication = []
for i in range(N):
    if diabetes_type[i] == "Type 1":
        med = "Insulin"
    elif hba1c[i] > 9.0:
        med = np.random.choice(["Insulin", "GLP-1 Agonist", "Metformin"], p=[0.5, 0.3, 0.2])
    elif hba1c[i] > 7.5:
        med = np.random.choice(medications_list, p=[0.30, 0.20, 0.15, 0.15, 0.10, 0.10])
    else:
        med = np.random.choice(medications_list, p=[0.45, 0.10, 0.10, 0.15, 0.10, 0.10])
    primary_medication.append(med)

primary_medication = np.array(primary_medication)

# number of medications increases with severity
num_medications = np.where(
    hba1c > 9, np.random.randint(2, 5, N),
    np.where(hba1c > 7.5, np.random.randint(1, 4, N),
             np.random.randint(1, 3, N))
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Hospital Encounter Details

# COMMAND ----------

# admission type
admission_type = np.where(
    num_comorbidities >= 3,
    np.random.choice(["Emergency", "Urgent", "Elective"], N, p=[0.45, 0.30, 0.25]),
    np.where(
        num_comorbidities >= 1,
        np.random.choice(["Emergency", "Urgent", "Elective"], N, p=[0.25, 0.30, 0.45]),
        np.random.choice(["Emergency", "Urgent", "Elective"], N, p=[0.15, 0.25, 0.60])
    )
)

admission_source = np.random.choice(
    ["Emergency Room", "Physician Referral", "Transfer from Another Facility"],
    N,
    p=[0.35, 0.50, 0.15]
)

# discharge disposition
discharge_disp = np.random.choice(
    ["Discharged to Home", "Home Health Service", "Skilled Nursing Facility",
     "Rehab Facility", "Left AMA"],
    N,
    p=[0.55, 0.20, 0.12, 0.08, 0.05]
)

# length of stay -- depends on severity
los_base = 2 + num_comorbidities * 0.8 + (hba1c - 7) * 0.3
los_noise = np.random.exponential(1.5, N)
length_of_stay = (los_base + los_noise).clip(1, 21).astype(int)

# number of procedures and lab tests
num_lab_procedures = (np.random.poisson(lam=4, size=N) + num_comorbidities).clip(1, 20)
num_procedures = np.random.poisson(lam=1.5, size=N).clip(0, 6)

# prior year utilization
num_outpatient_prev = np.random.poisson(lam=2, size=N).clip(0, 15)
num_emergency_prev = np.random.poisson(lam=0.5, size=N).clip(0, 8)
num_inpatient_prev = np.random.poisson(lam=0.3, size=N).clip(0, 5)

print(f"avg length of stay: {length_of_stay.mean():.1f} days")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cost Data
# MAGIC
# MAGIC Modeled loosely after average diabetes hospitalization costs from HCUP data.

# COMMAND ----------

# medication cost -- daily cost * LOS
med_daily_cost = {
    "Metformin": 2.5, "Insulin": 25, "Sulfonylurea": 5,
    "DPP-4 Inhibitor": 15, "GLP-1 Agonist": 30, "SGLT2 Inhibitor": 18
}
medication_cost = np.array([
    med_daily_cost[m] * length_of_stay[i] * num_medications[i] + np.random.normal(0, 50)
    for i, m in enumerate(primary_medication)
]).clip(20).round(2)

# lab cost
lab_cost = (num_lab_procedures * 85 + np.random.normal(0, 100, N)).clip(50).round(2)

# procedure cost
procedure_cost = (num_procedures * 1200 + np.random.normal(0, 300, N)).clip(0).round(2)

# room + board
room_cost = (length_of_stay * 1500 + np.random.normal(0, 200, N)).clip(500).round(2)

total_charges = (medication_cost + lab_cost + procedure_cost + room_cost).round(2)

print(f"avg total charges: ${total_charges.mean():,.0f}")
print(f"median total charges: ${np.median(total_charges):,.0f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Readmission Flag (Target Variable)
# MAGIC
# MAGIC 30-day readmission is the main outcome we want to predict later.

# COMMAND ----------

# readmission probability based on risk factors
readmit_logit = (
    -2.5
    + 0.015 * (age - 50)
    + 0.08 * (hba1c - 7)
    + 0.12 * num_comorbidities
    + 0.04 * (length_of_stay - 4)
    + 0.15 * num_emergency_prev
    + 0.10 * num_inpatient_prev
    + 0.3 * (admission_type == "Emergency").astype(int)
    - 0.2 * (discharge_disp == "Discharged to Home").astype(int)
    + 0.25 * (discharge_disp == "Left AMA").astype(int)
    + np.random.normal(0, 0.3, N)
)

readmit_prob = 1 / (1 + np.exp(-readmit_logit))
readmitted_30day = np.random.binomial(1, readmit_prob)

print(f"overall readmission rate: {readmitted_30day.mean():.1%}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Admission Dates
# MAGIC
# MAGIC Random dates across 2022–2024 for time-series analysis.

# COMMAND ----------

start_date = datetime(2022, 1, 1)
end_date = datetime(2024, 12, 31)
date_range_days = (end_date - start_date).days

admission_dates = [start_date + timedelta(days=int(np.random.randint(0, date_range_days))) for _ in range(N)]
discharge_dates = [admission_dates[i] + timedelta(days=int(length_of_stay[i])) for i in range(N)]

# COMMAND ----------

# MAGIC %md
# MAGIC ## Assemble DataFrame

# COMMAND ----------

df = pd.DataFrame({
    "patient_id": patient_ids,
    "age": age,
    "gender": gender,
    "race": race,
    "bmi": bmi,
    "diabetes_type": diabetes_type,
    "years_with_diabetes": years_with_diabetes,
    "hba1c": hba1c,
    "fasting_glucose": fasting_glucose,
    "bp_systolic": bp_sys,
    "bp_diastolic": bp_dia,
    "cholesterol_total": cholesterol_total,
    "ldl": ldl,
    "hdl": hdl,
    "triglycerides": triglycerides,
    "has_hypertension": has_hypertension,
    "has_kidney_disease": has_kidney_disease,
    "has_retinopathy": has_retinopathy,
    "has_neuropathy": has_neuropathy,
    "has_cardiovascular": has_cardiovascular,
    "num_comorbidities": num_comorbidities,
    "primary_medication": primary_medication,
    "num_medications": num_medications,
    "admission_type": admission_type,
    "admission_source": admission_source,
    "discharge_disposition": discharge_disp,
    "admission_date": admission_dates,
    "discharge_date": discharge_dates,
    "length_of_stay": length_of_stay,
    "num_lab_procedures": num_lab_procedures,
    "num_procedures": num_procedures,
    "num_outpatient_prev_year": num_outpatient_prev,
    "num_emergency_prev_year": num_emergency_prev,
    "num_inpatient_prev_year": num_inpatient_prev,
    "medication_cost": medication_cost,
    "lab_cost": lab_cost,
    "procedure_cost": procedure_cost,
    "room_cost": room_cost,
    "total_charges": total_charges,
    "readmitted_30day": readmitted_30day
})

print(f"dataframe shape: {df.shape}")
df.head(10)

# COMMAND ----------

# quick sanity checks
print(df.dtypes)
print("\n--- nulls ---")
print(df.isnull().sum().sum())  # should be 0

# COMMAND ----------

# MAGIC %md
# MAGIC ## Save to Bronze Delta Table

# COMMAND ----------

spark_df = spark.createDataFrame(df)

spark_df.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("diabetes_bronze.patient_encounters")

print("bronze table written successfully")

# COMMAND ----------

# verify
display(spark.sql("SELECT COUNT(*) as total_records FROM diabetes_bronze.patient_encounters"))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- quick look at the table
# MAGIC SELECT diabetes_type, COUNT(*) as cnt, ROUND(AVG(hba1c), 1) as avg_hba1c
# MAGIC FROM diabetes_bronze.patient_encounters
# MAGIC GROUP BY diabetes_type
# MAGIC ORDER BY cnt DESC
