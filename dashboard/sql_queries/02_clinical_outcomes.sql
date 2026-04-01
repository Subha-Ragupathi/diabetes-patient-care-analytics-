-- Clinical Outcomes Dashboard Page
-- HbA1c analysis, comorbidity breakdown, medication patterns

-- Glycemic control distribution
SELECT glycemic_control,
       SUM(patient_count) as patient_count,
       ROUND(AVG(avg_hba1c), 1) as avg_hba1c,
       ROUND(AVG(avg_glucose), 0) as avg_glucose,
       ROUND(AVG(readmission_rate), 1) as readmission_rate
FROM diabetes_gold.clinical_outcomes
GROUP BY glycemic_control
ORDER BY avg_hba1c;

-- Comorbidity prevalence
SELECT
    SUM(hypertension_count) as hypertension,
    SUM(kidney_disease_count) as kidney_disease,
    SUM(retinopathy_count) as retinopathy,
    SUM(neuropathy_count) as neuropathy,
    SUM(cardiovascular_count) as cardiovascular,
    SUM(patient_count) as total_patients
FROM diabetes_gold.clinical_outcomes;

-- Avg HbA1c by medication
SELECT primary_medication,
       SUM(patient_count) as patient_count,
       ROUND(SUM(patient_count * avg_hba1c) / SUM(patient_count), 2) as weighted_avg_hba1c,
       ROUND(AVG(avg_glucose), 0) as avg_glucose
FROM diabetes_gold.clinical_outcomes
GROUP BY primary_medication
ORDER BY weighted_avg_hba1c DESC;

-- Glycemic control by diabetes type
SELECT diabetes_type, glycemic_control,
       SUM(patient_count) as patient_count,
       ROUND(AVG(readmission_rate), 1) as readmission_rate
FROM diabetes_gold.clinical_outcomes
GROUP BY diabetes_type, glycemic_control
ORDER BY diabetes_type, glycemic_control;

-- Comorbidity count by glycemic control
SELECT glycemic_control,
       ROUND(AVG(avg_comorbidities), 2) as avg_comorbidities,
       SUM(patient_count) as patient_count
FROM diabetes_gold.clinical_outcomes
GROUP BY glycemic_control
ORDER BY avg_comorbidities DESC;
