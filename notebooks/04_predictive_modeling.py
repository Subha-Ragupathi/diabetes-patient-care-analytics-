# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Predictive Modeling
# MAGIC
# MAGIC Two models:
# MAGIC 1. **Classification** — predict 30-day readmission (yes/no)
# MAGIC 2. **Regression** — predict total hospital charges

# COMMAND ----------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import (classification_report, confusion_matrix, roc_auc_score,
                             roc_curve, mean_absolute_error, mean_squared_error, r2_score)

import warnings
warnings.filterwarnings("ignore")

# COMMAND ----------

df = spark.table("diabetes_silver.patient_encounters_clean").toPandas()
print(f"loaded {len(df)} records")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Feature Preparation

# COMMAND ----------

# features for modeling
feature_cols = [
    "age", "bmi", "hba1c", "fasting_glucose", "bp_systolic", "bp_diastolic",
    "cholesterol_total", "ldl", "hdl", "triglycerides",
    "has_hypertension", "has_kidney_disease", "has_retinopathy",
    "has_neuropathy", "has_cardiovascular", "num_comorbidities",
    "num_medications", "length_of_stay", "num_lab_procedures", "num_procedures",
    "num_outpatient_prev_year", "num_emergency_prev_year", "num_inpatient_prev_year",
    "total_prev_year_visits", "is_high_utilizer", "years_with_diabetes"
]

# encode categorical features
le_gender = LabelEncoder()
df["gender_enc"] = le_gender.fit_transform(df["gender"])

le_dtype = LabelEncoder()
df["diabetes_type_enc"] = le_dtype.fit_transform(df["diabetes_type"])

le_admit = LabelEncoder()
df["admission_type_enc"] = le_admit.fit_transform(df["admission_type"])

le_discharge = LabelEncoder()
df["discharge_disp_enc"] = le_discharge.fit_transform(df["discharge_disposition"])

le_med = LabelEncoder()
df["medication_enc"] = le_med.fit_transform(df["primary_medication"])

encoded_cols = ["gender_enc", "diabetes_type_enc", "admission_type_enc",
                "discharge_disp_enc", "medication_enc"]

all_features = feature_cols + encoded_cols
print(f"total features: {len(all_features)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC ## Part 1: Readmission Prediction

# COMMAND ----------

X = df[all_features].copy()
y = df["readmitted_30day"]

print(f"target distribution:\n{y.value_counts()}")
print(f"\nreadmission rate: {y.mean():.1%}")

# COMMAND ----------

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2,
                                                      random_state=42, stratify=y)
print(f"train: {len(X_train)}, test: {len(X_test)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Logistic Regression (baseline)

# COMMAND ----------

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

lr = LogisticRegression(max_iter=1000, random_state=42)
lr.fit(X_train_scaled, y_train)

lr_pred = lr.predict(X_test_scaled)
lr_prob = lr.predict_proba(X_test_scaled)[:, 1]

print("=== Logistic Regression ===")
print(classification_report(y_test, lr_pred))
print(f"ROC AUC: {roc_auc_score(y_test, lr_prob):.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Random Forest

# COMMAND ----------

rf = RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_split=10,
                            random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)

rf_pred = rf.predict(X_test)
rf_prob = rf.predict_proba(X_test)[:, 1]

print("=== Random Forest ===")
print(classification_report(y_test, rf_pred))
print(f"ROC AUC: {roc_auc_score(y_test, rf_prob):.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gradient Boosting

# COMMAND ----------

gb = GradientBoostingClassifier(n_estimators=200, max_depth=5, learning_rate=0.1,
                                 random_state=42)
gb.fit(X_train, y_train)

gb_pred = gb.predict(X_test)
gb_prob = gb.predict_proba(X_test)[:, 1]

print("=== Gradient Boosting ===")
print(classification_report(y_test, gb_pred))
print(f"ROC AUC: {roc_auc_score(y_test, gb_prob):.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Model Comparison — ROC Curves

# COMMAND ----------

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# ROC curves
for name, prob in [("Logistic Regression", lr_prob), ("Random Forest", rf_prob),
                   ("Gradient Boosting", gb_prob)]:
    fpr, tpr, _ = roc_curve(y_test, prob)
    auc_val = roc_auc_score(y_test, prob)
    axes[0].plot(fpr, tpr, label=f"{name} (AUC={auc_val:.3f})")

axes[0].plot([0, 1], [0, 1], "k--", alpha=0.5)
axes[0].set_xlabel("False Positive Rate")
axes[0].set_ylabel("True Positive Rate")
axes[0].set_title("ROC Curves — Readmission Prediction")
axes[0].legend()

# confusion matrix for best model (gradient boosting)
cm = confusion_matrix(y_test, gb_pred)
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=axes[1],
            xticklabels=["No Readmit", "Readmit"],
            yticklabels=["No Readmit", "Readmit"])
axes[1].set_title("Confusion Matrix — Gradient Boosting")
axes[1].set_ylabel("Actual")
axes[1].set_xlabel("Predicted")

plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ### Feature Importance

# COMMAND ----------

feat_imp = pd.DataFrame({
    "feature": all_features,
    "importance": gb.feature_importances_
}).sort_values("importance", ascending=True).tail(15)

plt.figure(figsize=(10, 7))
plt.barh(feat_imp["feature"], feat_imp["importance"], color="steelblue")
plt.title("Top 15 Features — Readmission Prediction (Gradient Boosting)")
plt.xlabel("Feature Importance")
plt.tight_layout()
plt.show()

# COMMAND ----------

# cross validation on best model
cv_scores = cross_val_score(gb, X, y, cv=5, scoring="roc_auc")
print(f"5-fold CV AUC: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC ## Part 2: Cost Prediction

# COMMAND ----------

# for cost prediction, remove cost-related leakage features
cost_features = [f for f in all_features if f not in ["length_of_stay"]]
# keep LOS actually, its known at discharge. remove sub-costs though
# wait, the sub-costs aren't in our feature list anyway. we're good.

X_cost = df[all_features].copy()
y_cost = df["total_charges"]

X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(
    X_cost, y_cost, test_size=0.2, random_state=42
)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Linear Regression (baseline)

# COMMAND ----------

lr_cost = LinearRegression()
lr_cost.fit(X_train_c, y_train_c)

lr_cost_pred = lr_cost.predict(X_test_c)

print("=== Linear Regression (Cost) ===")
print(f"MAE:  ${mean_absolute_error(y_test_c, lr_cost_pred):,.0f}")
print(f"RMSE: ${np.sqrt(mean_squared_error(y_test_c, lr_cost_pred)):,.0f}")
print(f"R²:   {r2_score(y_test_c, lr_cost_pred):.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Random Forest Regressor

# COMMAND ----------

rf_cost = RandomForestRegressor(n_estimators=200, max_depth=15, random_state=42, n_jobs=-1)
rf_cost.fit(X_train_c, y_train_c)

rf_cost_pred = rf_cost.predict(X_test_c)

print("=== Random Forest (Cost) ===")
print(f"MAE:  ${mean_absolute_error(y_test_c, rf_cost_pred):,.0f}")
print(f"RMSE: ${np.sqrt(mean_squared_error(y_test_c, rf_cost_pred)):,.0f}")
print(f"R²:   {r2_score(y_test_c, rf_cost_pred):.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gradient Boosting Regressor

# COMMAND ----------

gb_cost = GradientBoostingRegressor(n_estimators=200, max_depth=5, learning_rate=0.1,
                                     random_state=42)
gb_cost.fit(X_train_c, y_train_c)

gb_cost_pred = gb_cost.predict(X_test_c)

print("=== Gradient Boosting (Cost) ===")
print(f"MAE:  ${mean_absolute_error(y_test_c, gb_cost_pred):,.0f}")
print(f"RMSE: ${np.sqrt(mean_squared_error(y_test_c, gb_cost_pred)):,.0f}")
print(f"R²:   {r2_score(y_test_c, gb_cost_pred):.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Cost Model Evaluation

# COMMAND ----------

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# actual vs predicted
axes[0].scatter(y_test_c, gb_cost_pred, alpha=0.15, s=8, color="steelblue")
axes[0].plot([0, y_test_c.max()], [0, y_test_c.max()], "r--", linewidth=2)
axes[0].set_xlabel("Actual Charges ($)")
axes[0].set_ylabel("Predicted Charges ($)")
axes[0].set_title("Actual vs Predicted — Gradient Boosting")

# residuals
residuals = y_test_c - gb_cost_pred
axes[1].hist(residuals, bins=50, color="coral", edgecolor="white")
axes[1].set_title("Residual Distribution")
axes[1].set_xlabel("Residual ($)")
axes[1].axvline(0, color="black", linestyle="--")

plt.tight_layout()
plt.show()

# COMMAND ----------

# cost feature importance
cost_imp = pd.DataFrame({
    "feature": all_features,
    "importance": gb_cost.feature_importances_
}).sort_values("importance", ascending=True).tail(15)

plt.figure(figsize=(10, 7))
plt.barh(cost_imp["feature"], cost_imp["importance"], color="coral")
plt.title("Top 15 Features — Cost Prediction (Gradient Boosting)")
plt.xlabel("Feature Importance")
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC
# MAGIC | Model | Task | Best Metric |
# MAGIC |-------|------|-------------|
# MAGIC | Gradient Boosting Classifier | Readmission | ROC AUC (see above) |
# MAGIC | Gradient Boosting Regressor | Cost | R² (see above) |
# MAGIC
# MAGIC Key predictors for **readmission**: num_comorbidities, emergency visits prev year, hba1c, admission type, LOS
# MAGIC
# MAGIC Key predictors for **cost**: length_of_stay, num_procedures, num_lab_procedures, num_comorbidities
