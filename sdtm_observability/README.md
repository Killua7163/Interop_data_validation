# SDTM Observability — ONCO-2024-INT

Data quality observability layer for the ONCO-2024-INT oncology clinical trial.
Built on dbt + DuckDB + Great Expectations + Elementary.

## Stack

| Tool | Role | Free? |
|---|---|---|
| DuckDB | Local query engine | ✓ Open source |
| dbt Core | Transformations + tests + lineage | ✓ Open source |
| Great Expectations | Domain-level validation suites | ✓ Open source |
| Elementary | Anomaly detection + observability report | ✓ Open source |
| Apache Iceberg | Open table format | ✓ Open source |
| BigQuery Sandbox | Cloud production target | ✓ Free tier |

## Quick start

```bash
# 1. Install dependencies
pip install dbt-core dbt-duckdb dbt-bigquery great-expectations elementary-data pandas pyarrow

# 2. Install dbt packages
dbt deps

# 3. Run the full pipeline
python run_pipeline.py

# 4. View dbt lineage
dbt docs serve
```

## Project structure

```
sdtm_observability/
├── data/raw/               ← SDTM CSV files (AE, LB, RS, EX)
├── models/
│   ├── staging/            ← One model per SDTM domain
│   └── marts/              ← Patient summary + safety signals
├── expectations/           ← Great Expectations suites (Phase 3)
├── scripts/                ← Data generation + utilities
├── dbt_project.yml
├── profiles.yml            ← DuckDB (dev) + BigQuery (prod)
├── packages.yml
└── run_pipeline.py         ← One-command runner
```

## Running tests

```bash
dbt test                          # All tests, dev (DuckDB)
dbt test --target prod            # All tests, prod (BigQuery)
dbt test --select stg_ae          # Single model
dbt test --select tag:safety      # Tagged tests only
```
