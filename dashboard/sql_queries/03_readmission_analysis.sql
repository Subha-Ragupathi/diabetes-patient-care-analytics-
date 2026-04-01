-- Readmission Analysis Dashboard Page
-- 30-day readmission rates by various dimensions

-- Overall readmission KPI
SELECT SUM(readmitted_count) as total_readmissions,
       SUM(patient_count) as total_patients,
       ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as overall_readmission_rate
FROM diabetes_gold.readmission_analysis;

-- Readmission by admission type
SELECT admission_type,
       SUM(patient_count) as patient_count,
       SUM(readmitted_count) as readmissions,
       ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as readmission_rate
FROM diabetes_gold.readmission_analysis
GROUP BY admission_type
ORDER BY readmission_rate DESC;

-- Readmission by age group
SELECT age_group,
       SUM(patient_count) as patient_count,
       SUM(readmitted_count) as readmissions,
       ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as readmission_rate
FROM diabetes_gold.readmission_analysis
GROUP BY age_group
ORDER BY age_group;

-- Readmission by comorbidity risk
SELECT comorbidity_risk,
       SUM(patient_count) as patient_count,
       SUM(readmitted_count) as readmissions,
       ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as readmission_rate,
       ROUND(AVG(avg_charges), 0) as avg_charges
FROM diabetes_gold.readmission_analysis
GROUP BY comorbidity_risk
ORDER BY readmission_rate DESC;

-- Readmission by discharge disposition
SELECT discharge_disposition,
       SUM(patient_count) as patient_count,
       ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as readmission_rate
FROM diabetes_gold.readmission_analysis
GROUP BY discharge_disposition
ORDER BY readmission_rate DESC;

-- Readmission by glycemic control
SELECT glycemic_control,
       SUM(patient_count) as patient_count,
       ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as readmission_rate,
       ROUND(AVG(avg_hba1c), 1) as avg_hba1c
FROM diabetes_gold.readmission_analysis
GROUP BY glycemic_control
ORDER BY readmission_rate DESC;

-- High utilizers vs normal
SELECT
    CASE WHEN is_high_utilizer = 1 THEN 'High Utilizer' ELSE 'Normal' END as utilizer_type,
    SUM(patient_count) as patient_count,
    ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as readmission_rate,
    ROUND(AVG(avg_charges), 0) as avg_charges,
    ROUND(AVG(avg_los), 1) as avg_los
FROM diabetes_gold.readmission_analysis
GROUP BY is_high_utilizer;

-- LOS category impact on readmission
SELECT los_category,
       SUM(patient_count) as patient_count,
       ROUND(SUM(readmitted_count) * 100.0 / SUM(patient_count), 1) as readmission_rate
FROM diabetes_gold.readmission_analysis
GROUP BY los_category
ORDER BY readmission_rate DESC;
