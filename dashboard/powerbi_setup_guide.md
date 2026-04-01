# Power BI Dashboard Setup

## Connection Options

### Option A: CSV Export (Community Edition)
Since Databricks CE doesn't support direct JDBC/ODBC, export Gold tables as CSV:

```python
# run this in Databricks after notebook 05
for table in ["patient_demographics_summary", "clinical_outcomes", "readmission_analysis",
              "cost_analysis", "monthly_trends", "kpi_summary"]:
    spark.table(f"diabetes_gold.{table}").toPandas().to_csv(f"/dbfs/tmp/{table}.csv", index=False)
    print(f"exported {table}")
```

Then download from DBFS and load into Power BI via **Get Data → Text/CSV**.

### Option B: Databricks Connector (Paid Tier)
1. In Power BI Desktop → Get Data → Azure Databricks
2. Enter your workspace URL and cluster HTTP path
3. Authenticate with personal access token
4. Select tables from `diabetes_gold` schema

---

## Dashboard Layout

### Page 1: Patient Overview
**KPI Cards (top row):**
- Total Patients
- Average Age
- Average HbA1c
- 30-Day Readmission Rate
- Average Total Charges
- Average Length of Stay

**Visuals:**
- Donut chart: Diabetes Type split (Type 1 / Type 2 / Gestational)
- Stacked bar: Age Group by Gender
- Treemap: BMI Category distribution
- Bar chart: Race distribution
- Table: Summary stats by diabetes type

**Data source:** `patient_demographics_summary`, `kpi_summary`

---

### Page 2: Clinical Outcomes
**KPI Cards:**
- % Well Controlled (HbA1c < 7)
- % Very Poor Control (HbA1c > 9)
- Average Comorbidities per Patient

**Visuals:**
- Gauge chart: Average HbA1c vs target (7.0)
- Horizontal bar: Comorbidity prevalence rates
- Clustered bar: HbA1c by Primary Medication
- Matrix: Glycemic Control × Diabetes Type with readmission rate as values
- Line chart: Avg comorbidities by glycemic control level

**Data source:** `clinical_outcomes`

---

### Page 3: Readmission Analysis
**KPI Cards:**
- Overall Readmission Rate
- Total Readmissions
- High Utilizer Readmission Rate vs Normal

**Visuals:**
- Clustered bar: Readmission rate by Admission Type
- Bar chart: Readmission rate by Age Group
- Stacked bar: Readmission rate by Comorbidity Risk tier
- Horizontal bar: Readmission rate by Discharge Disposition
- Column chart: Readmission rate by Glycemic Control
- Card comparison: High Utilizer vs Normal patients (readmission rate, avg cost, avg LOS)

**Data source:** `readmission_analysis`

---

### Page 4: Cost Breakdown
**KPI Cards:**
- Average Total Charges
- Average Cost Per Day
- Total Revenue

**Visuals:**
- Donut chart: Cost component breakdown (Medication / Lab / Procedure / Room)
- Clustered bar: Avg charges by Admission Type
- Bar chart: Avg charges by Comorbidity Risk
- Scatter plot: Avg LOS vs Avg Charges (by diabetes type)
- Line chart: Quarterly cost trend
- Table: Cost by LOS Category

**Data source:** `cost_analysis`, `monthly_trends`

---

## Color Theme
Suggested palette for healthcare dashboard:
- Primary: `#2B6CB0` (blue)
- Secondary: `#38A169` (green)
- Accent: `#E53E3E` (red for alerts/poor outcomes)
- Neutral: `#718096` (gray)
- Background: `#F7FAFC` (light gray)

## Filters / Slicers
Add these as slicers on each page where applicable:
- Diabetes Type
- Age Group
- Gender
- Admission Year
- Glycemic Control Level

## Tips
- Use conditional formatting on readmission rate columns (green < 15%, yellow 15-25%, red > 25%)
- Add tooltips with patient count to all bar charts so users can see sample size
- Use bookmarks to create a navigation bar between pages
