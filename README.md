# SDTM Clinical Data Observability Framework

A clinical data engineering and observability framework that transforms raw **SDTM-style clinical trial data** into clean, tested, and analysis-ready tables using **Python, dbt, DuckDB, and SQL**.

This project simulates a real-world data pipeline used in clinical research environments, where raw patient-level trial data must be cleaned, standardized, validated, and converted into meaningful safety and response analytics.

---

## Project Overview

Clinical trial data is highly structured, domain-specific, and sensitive to data quality issues. A small mistake in patient identifiers, lab values, adverse event grades, or treatment response data can impact downstream analysis and reporting.

This project demonstrates how a modern data engineering workflow can be used to process clinical trial data in a reliable and transparent way.

The pipeline follows a simple but powerful architecture:

```text
Synthetic SDTM Data
        ↓
Raw CSV Files
        ↓
dbt Source Definitions
        ↓
Staging Models
        ↓
Mart / Reporting Models
        ↓
Data Quality Tests
        ↓
Documentation and Lineage
```

The framework is designed for learning, portfolio demonstration, and hands-on practice with dbt-based data modeling.

---

## What This Project Solves

This project answers common clinical analytics questions such as:

- Which patients experienced adverse events?
- Which adverse events were serious?
- Which adverse events were Grade 3 or higher?
- Which lab results were abnormal?
- What was each patient’s best treatment response?
- Which patients had dose reductions?
- Which adverse events may indicate potential safety signals?
- Can we validate the quality of clinical trial data before reporting?

Instead of only storing raw CSV files, this project creates a structured data pipeline that turns raw clinical data into reliable analytical outputs.

---

## Clinical Domains Used

The project uses synthetic SDTM-style clinical trial domains.

| Domain | File | Description |
|---|---|---|
| AE | `ae.csv` | Adverse Events such as nausea, fatigue, neutropenia, vomiting |
| LB | `lb.csv` | Laboratory results such as ALT, AST, WBC, hemoglobin |
| RS | `rs.csv` | Disease response assessments such as CR, PR, SD, PD |
| EX | `ex.csv` | Exposure and dosing records for treatment cycles |

These domains are commonly used in clinical trial data processing and safety analysis.

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python | Generates synthetic SDTM-style CSV data and orchestrates the pipeline |
| dbt Core | Builds SQL-based data transformation models |
| DuckDB | Local analytical database for development |
| SQL | Performs cleaning, transformation, joins, and aggregations |
| dbt Tests | Validates data quality rules |
| dbt Docs | Generates documentation and lineage |
| dbt Packages | Adds advanced testing and observability capabilities |
| BigQuery | Optional production-style target configuration |

---

## Project Architecture

```text
sdtm_observability/
├── data/
│   └── raw/
│       ├── ae.csv
│       ├── lb.csv
│       ├── rs.csv
│       └── ex.csv
│
├── models/
│   ├── sources.yml
│   │
│   ├── staging/
│   │   ├── stg_ae.sql
│   │   ├── stg_lb.sql
│   │   ├── stg_rs.sql
│   │   ├── stg_ex.sql
│   │   └── schema.yml
│   │
│   └── marts/
│       ├── mart_patient_summary.sql
│       ├── mart_ae_safety_signals.sql
│       └── schema.yml
│
├── scripts/
│   └── generate_sdtm_data.py
│
├── dbt_project.yml
├── profiles.yml
├── packages.yml
├── run_pipeline.py
├── .env.example
├── .gitignore
└── README.md
```

---

## Data Flow

### 1. Raw Data Layer

The raw layer contains synthetic SDTM-style CSV files.

Location:

```text
data/raw/
```

Example raw files:

```text
ae.csv  → adverse events
lb.csv  → lab results
rs.csv  → disease response
ex.csv  → exposure / dosing
```

This layer represents the original source data before transformation.

---

### 2. dbt Source Layer

The file `models/sources.yml` defines raw data sources for dbt.

Example:

```sql
{{ source('sdtm_raw', 'ae') }}
```

This tells dbt to read the raw AE source.

In this project, DuckDB reads CSV files using:

```sql
read_csv_auto('data/raw/ae.csv')
```

This allows dbt models to reference raw CSV data in a clean and reusable way.

---

### 3. Staging Layer

The staging layer cleans and standardizes the raw clinical data.

Location:

```text
models/staging/
```

Staging models perform tasks such as:

- Renaming SDTM column names into readable column names
- Casting string values into dates, numbers, and booleans
- Creating useful analytical flags
- Calculating basic derived fields
- Preparing data for downstream marts

Example transformation:

```text
USUBJID  → subject_id
AETOXGR  → ae_toxicity_grade
AESER    → is_serious
AESTDTC  → ae_start_date
AEENDTC  → ae_end_date
```

Staging models are configured as **views** because they mainly perform lightweight cleaning and standardization.

---

### 4. Mart Layer

The mart layer creates final reporting and analysis-ready tables.

Location:

```text
models/marts/
```

Mart models combine multiple staging models and create business-level summaries.

Current mart models:

| Model | Description |
|---|---|
| `mart_patient_summary` | Creates one row per patient with safety, lab, response, and dosing metrics |
| `mart_ae_safety_signals` | Summarizes adverse events and flags potential safety signals |

Mart models are configured as **tables** because they are final analytical outputs that can be used by dashboards, analysts, or downstream reporting tools.

---

## Main Models

### `stg_ae.sql`

Cleans adverse event data.

Key outputs:

```text
subject_id
ae_seq
ae_decoded_term
ae_verbatim_term
ae_severity
ae_toxicity_grade
is_serious
ae_start_date
ae_end_date
ae_duration_days
is_high_grade
```

Example logic:

- Converts toxicity grade into a numeric field
- Converts serious event flag into a boolean
- Calculates adverse event duration
- Flags high-grade adverse events where toxicity grade is 3 or higher

---

### `stg_lb.sql`

Cleans laboratory results.

Key outputs:

```text
subject_id
lab_test_code
lab_test_name
result_numeric
result_unit
normal_range_low
normal_range_high
lab_date
abnormality_flag
is_abnormal
```

Example logic:

- Converts lab result values into numeric fields
- Compares lab values against normal ranges
- Flags results as LOW, NORMAL, or HIGH
- Creates a boolean abnormality flag

---

### `stg_rs.sql`

Cleans disease response assessment data.

Key outputs:

```text
subject_id
response_result
response_decoded
response_rank
is_response
response_date
assessment_num
```

Example logic:

- Converts response categories into ranked values
- Flags CR and PR as treatment responses
- Sequences response assessments by patient and date

Response ranking:

| Response | Rank | Meaning |
|---|---:|---|
| CR | 1 | Complete Response |
| PR | 2 | Partial Response |
| SD | 3 | Stable Disease |
| PD | 4 | Progressive Disease |
| NE | 5 | Not Evaluable |

---

### `stg_ex.sql`

Cleans exposure and dosing data.

Key outputs:

```text
subject_id
cycle_seq
treatment_name
dose_amount
dose_unit
dose_start_date
dose_end_date
is_dose_reduced
dose_intensity_pct
days_since_prev_cycle
```

Example logic:

- Converts dose amount into a numeric field
- Flags dose reductions
- Calculates dose intensity percentage
- Calculates days between treatment cycles

---

### `mart_patient_summary.sql`

Creates a patient-level summary table.

Final grain:

```text
One row per patient
```

This model combines AE, LB, RS, and EX staging models to produce a complete patient summary.

Example metrics:

```text
total_aes
max_ae_grade
serious_ae_count
high_grade_ae_count
total_lab_results
abnormal_lab_count
peak_alt
nadir_wbc
best_response
total_cycles
dose_reduction_count
min_dose_intensity_pct
```

This table is useful for patient-level clinical safety and response reporting.

---

### `mart_ae_safety_signals.sql`

Creates an adverse event safety signal table.

Final grain:

```text
One row per adverse event term
```

Example metrics:

```text
ae_term
affected_subjects
total_occurrences
max_grade
serious_count
high_grade_count
associated_dose_reductions
serious_rate_pct
is_safety_signal
```

A potential safety signal is flagged when:

```text
The adverse event occurs in at least 2 patients
AND
The maximum toxicity grade is 3 or higher
```

This model demonstrates how clinical data can be summarized to identify potential safety concerns.

---

## Example Transformation

Raw adverse event data:

```text
USUBJID = PT-001
AEDECOD = NEUTROPENIA
AETOXGR = 4
AESER = Y
AESTDTC = 2024-03-15
AEENDTC = 2024-03-20
```

After staging:

```text
subject_id = PT-001
ae_decoded_term = NEUTROPENIA
ae_toxicity_grade = 4
is_serious = true
is_high_grade = true
ae_duration_days = 5
```

After mart transformation:

```text
subject_id = PT-001
max_ae_grade = 4
serious_ae_count = 1
high_grade_ae_count = 1
```

This shows how a raw clinical record becomes a clean analytical metric.

---

## dbt Project Configuration

The main dbt configuration is in:

```text
dbt_project.yml
```

Important configuration:

```yaml
models:
  sdtm_observability:
    staging:
      +materialized: view
      +schema: staging
    marts:
      +materialized: table
      +schema: marts
```

This means:

| Folder | Materialization | Schema |
|---|---|---|
| `models/staging/` | View | staging |
| `models/marts/` | Table | marts |

Why this design?

- Staging models are views because they perform lightweight cleanup.
- Mart models are tables because they are final reporting outputs.
- Separate schemas keep the project organized.

---

## Data Quality Checks

This project includes dbt tests for both staging and mart models.

Examples of validation rules:

- `subject_id` should not be null
- AE toxicity grade should be between 1 and 5
- AE serious flag should contain only valid values
- Lab test values should be numeric and within expected ranges
- Lab abnormality flag should contain valid categories
- Response result should be CR, PR, SD, PD, or NE
- Patient summary should have one unique row per patient
- Safety signal percentages should be between 0 and 100

These tests help prevent invalid or incomplete data from reaching the final reporting layer.

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd sdtm_observability
```

---

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the environment:

```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install dbt-core dbt-duckdb pandas pyarrow
```

If using the optional BigQuery target:

```bash
pip install dbt-bigquery
```

---

### 4. Install dbt packages

```bash
dbt deps
```

This installs packages defined in:

```text
packages.yml
```

---

### 5. Generate sample SDTM data

```bash
python scripts/generate_sdtm_data.py
```

This creates synthetic clinical trial CSV files in:

```text
data/raw/
```

---

### 6. Run dbt models

```bash
dbt run
```

This builds the staging views and mart tables.

---

### 7. Run dbt tests

```bash
dbt test
```

This runs data quality checks defined in the YAML files.

---

### 8. Generate dbt documentation

```bash
dbt docs generate
dbt docs serve
```

This generates and serves dbt documentation, including model lineage.

---

## One-Command Pipeline

You can run the full workflow using:

```bash
python run_pipeline.py
```

This runs:

```text
1. Generate synthetic SDTM data
2. Install dbt packages
3. Build dbt models
4. Run dbt tests
5. Generate dbt documentation
```

To skip data generation:

```bash
python run_pipeline.py --skip-data
```

To run with a specific target:

```bash
python run_pipeline.py --target dev
```

---

## Useful dbt Commands

Check dbt connection:

```bash
dbt debug
```

Install packages:

```bash
dbt deps
```

Run all models:

```bash
dbt run
```

Run one model:

```bash
dbt run --select stg_ae
```

Run all tests:

```bash
dbt test
```

Run tests for one model:

```bash
dbt test --select stg_ae
```

Generate documentation:

```bash
dbt docs generate
dbt docs serve
```

Clean generated files:

```bash
dbt clean
```

---

## Key Learning Outcomes

This project demonstrates:

- How to structure a dbt project
- How to use `source()` for raw data
- How to use `ref()` for model dependencies
- How to build staging and mart layers
- How to clean clinical trial data with SQL
- How to create patient-level analytical summaries
- How to apply dbt data quality tests
- How to generate documentation and lineage
- How to run a local analytical pipeline using DuckDB

---

## Portfolio Talking Points

This project can be explained as:

> I built a clinical data engineering framework using Python, dbt, DuckDB, and SQL. The pipeline generates synthetic SDTM-style trial data, reads raw CSV files as dbt sources, standardizes them into staging views, builds patient-level and adverse event safety marts, and validates the results using dbt tests. It demonstrates raw-to-staging-to-mart modeling, data quality checks, documentation, and clinical safety analytics.

This project is useful for demonstrating experience with:

- Data modeling
- SQL transformations
- dbt project structure
- Healthcare / clinical trial data
- Data quality testing
- Local analytics development
- Pipeline orchestration

---

## Future Enhancements

Possible future improvements:

- Add more SDTM domains such as DM, CM, VS, and MH
- Add Great Expectations checkpoints
- Add Elementary observability reports
- Add GitHub Actions for CI/CD
- Add BigQuery production deployment
- Add alerting for failed tests
- Add dashboard layer using Power BI, Tableau, or Streamlit
- Add data freshness checks
- Add automated anomaly detection for record volume changes

---

## Important Notes

- This project uses synthetic data only.
- No real patient data is included.
- The project is intended for learning, demonstration, and portfolio use.
- Some observability tools are included as planned or optional enhancements.

---

## Summary

The SDTM Clinical Data Observability Framework shows how clinical trial data can be processed using a modern data engineering workflow.

It starts with raw SDTM-style CSV files, transforms them through dbt staging and mart models, validates the data with tests, and produces clean analytical tables for patient safety and response analysis.
