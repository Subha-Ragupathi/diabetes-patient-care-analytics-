# Diabetes Patient Care Analytics

End-to-end data analytics pipeline built on **Databricks Community Edition** with a **Power BI** dashboard layer. The project uses synthetic patient data modeled after real-world diabetes care patterns to explore clinical outcomes, hospital readmissions, and cost drivers.

## Architecture

```
Bronze (raw)  ──►  Silver (cleaned)  ──►  Gold (aggregated)  ──►  Power BI
```

Medallion architecture on Delta Lake. Each layer is a separate notebook so you can run them independently or chain with `%run`.

## Notebooks

| # | Notebook | Description |
|---|----------|-------------|
| 01 | `data_generation` | Generates ~12,000 synthetic diabetes patient records with realistic correlations |
| 02 | `data_exploration` | Exploratory analysis — distributions, correlations, missing values |
| 03 | `data_transformation` | Cleaning, feature engineering, Silver table creation |
| 04 | `predictive_modeling` | 30-day readmission prediction + cost regression |
| 05 | `gold_layer_aggregations` | Pre-aggregated tables optimized for BI consumption |

## Dashboard

Power BI dashboard connects to the Gold layer tables via Databricks SQL connector (or exported CSVs for Community Edition). Dashboard pages:

- **Patient Overview** — demographics, diabetes type split, BMI distribution
- **Clinical Outcomes** — HbA1c trends, complication rates, medication patterns
- **Readmission Analysis** — 30-day readmission rates by risk factors
- **Cost Breakdown** — cost drivers, cost by admission type, LOS vs cost

SQL queries for each page are in `dashboard/sql_queries/`.

## Setup

1. Import notebooks into Databricks Community Edition (File → Import)
2. Run notebooks in order (01 → 05)
3. For Power BI, either:
   - Connect via Databricks SQL connector (paid tier), or
   - Export Gold tables as CSV and load into Power BI Desktop

## Tech Stack

- Databricks Community Edition (Apache Spark, Delta Lake)
- Python (pandas, scikit-learn, matplotlib, seaborn)
- PySpark SQL
- Power BI Desktop

## Dataset

Fully synthetic — no real patient data. Generated using numpy random distributions calibrated against published diabetes statistics (CDC NDSR, ADA Standards of Care).
