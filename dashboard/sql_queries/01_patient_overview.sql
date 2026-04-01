-- Patient Overview Dashboard Page
-- KPI cards + demographic breakdowns

-- KPI Cards (top row)
SELECT * FROM diabetes_gold.kpi_summary;

-- Patient count by diabetes type
SELECT diabetes_type, SUM(patient_count) as total_patients,
       ROUND(AVG(avg_hba1c), 1) as avg_hba1c,
       ROUND(AVG(readmission_rate), 1) as readmission_rate
FROM diabetes_gold.patient_demographics_summary
GROUP BY diabetes_type
ORDER BY total_patients DESC;

-- Age group distribution
SELECT age_group, SUM(patient_count) as total_patients,
       ROUND(AVG(avg_bmi), 1) as avg_bmi,
       ROUND(AVG(avg_hba1c), 1) as avg_hba1c
FROM diabetes_gold.patient_demographics_summary
GROUP BY age_group
ORDER BY age_group;

-- Gender split
SELECT gender, SUM(patient_count) as total_patients,
       ROUND(AVG(readmission_rate), 1) as readmission_rate,
       ROUND(AVG(avg_total_charges), 0) as avg_charges
FROM diabetes_gold.patient_demographics_summary
GROUP BY gender;

-- BMI category breakdown
SELECT bmi_category, SUM(patient_count) as total_patients,
       ROUND(AVG(avg_hba1c), 1) as avg_hba1c,
       ROUND(AVG(readmission_rate), 1) as readmission_rate
FROM diabetes_gold.patient_demographics_summary
GROUP BY bmi_category
ORDER BY total_patients DESC;

-- Race distribution
SELECT race, SUM(patient_count) as total_patients,
       ROUND(AVG(avg_hba1c), 1) as avg_hba1c
FROM diabetes_gold.patient_demographics_summary
GROUP BY race
ORDER BY total_patients DESC;
