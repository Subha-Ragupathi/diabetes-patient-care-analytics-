-- Cost Analysis Dashboard Page
-- Cost drivers, breakdown by category, trends

-- Avg cost by admission type
SELECT admission_type,
       SUM(patient_count) as patient_count,
       ROUND(AVG(avg_total_charges), 0) as avg_charges,
       ROUND(SUM(total_charges_sum), 0) as total_charges,
       ROUND(AVG(avg_los), 1) as avg_los
FROM diabetes_gold.cost_analysis
GROUP BY admission_type
ORDER BY avg_charges DESC;

-- Cost breakdown components (avg across all patients)
SELECT ROUND(AVG(avg_medication_cost), 0) as avg_medication_cost,
       ROUND(AVG(avg_lab_cost), 0) as avg_lab_cost,
       ROUND(AVG(avg_procedure_cost), 0) as avg_procedure_cost,
       ROUND(AVG(avg_room_cost), 0) as avg_room_cost
FROM diabetes_gold.cost_analysis;

-- Cost by diabetes type
SELECT diabetes_type,
       SUM(patient_count) as patient_count,
       ROUND(AVG(avg_total_charges), 0) as avg_charges,
       ROUND(AVG(avg_cost_per_day), 0) as avg_cost_per_day
FROM diabetes_gold.cost_analysis
GROUP BY diabetes_type
ORDER BY avg_charges DESC;

-- Cost by glycemic control
SELECT glycemic_control,
       SUM(patient_count) as patient_count,
       ROUND(AVG(avg_total_charges), 0) as avg_charges,
       ROUND(AVG(readmission_rate), 1) as readmission_rate
FROM diabetes_gold.cost_analysis
GROUP BY glycemic_control
ORDER BY avg_charges DESC;

-- Cost by comorbidity risk
SELECT comorbidity_risk,
       SUM(patient_count) as patient_count,
       ROUND(AVG(avg_total_charges), 0) as avg_charges,
       ROUND(AVG(avg_los), 1) as avg_los
FROM diabetes_gold.cost_analysis
GROUP BY comorbidity_risk
ORDER BY avg_charges DESC;

-- Cost by LOS category
SELECT los_category,
       SUM(patient_count) as patient_count,
       ROUND(AVG(avg_total_charges), 0) as avg_charges,
       ROUND(AVG(avg_cost_per_day), 0) as avg_cost_per_day
FROM diabetes_gold.cost_analysis
GROUP BY los_category
ORDER BY avg_charges DESC;

-- Quarterly cost trends
SELECT admission_year, admission_quarter,
       SUM(patient_count) as admissions,
       ROUND(AVG(avg_total_charges), 0) as avg_charges,
       ROUND(SUM(total_charges_sum), 0) as total_charges
FROM diabetes_gold.cost_analysis
GROUP BY admission_year, admission_quarter
ORDER BY admission_year, admission_quarter;

-- Monthly trends
SELECT admission_year, admission_month,
       admissions,
       avg_charges,
       readmission_rate,
       avg_los
FROM diabetes_gold.monthly_trends
ORDER BY admission_year, admission_month;
