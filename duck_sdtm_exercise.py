"""
============================================================
  HANDS-ON DUCKDB EXERCISE — SDTM Clinical Data
  ONCO-2024-INT Style Dataset
============================================================

SETUP:
  pip install duckdb pandas

RUN:
  python duckdb_sdtm_exercise.py

Each section builds on the previous one.
Work through them in order. Exercises marked [YOU DO]
have a placeholder for you to fill in.
============================================================
"""

import duckdb
import pandas as pd

con = duckdb.connect()  # in-memory database, no file needed

# ─────────────────────────────────────────────
# DATASET SETUP — Synthetic SDTM domains
# Mirrors ONCO-2024-INT structure
# ─────────────────────────────────────────────

con.execute("""
CREATE TABLE ae AS SELECT * FROM (VALUES
  ('PT-001', 'AE', 1, 'NAUSEA',        'Nausea',                 'MILD',     2, 'N', '2024-03-01', '2024-03-05', 'CYCLE 1 DAY 1'),
  ('PT-001', 'AE', 2, 'FATIGUE',       'Fatigue',                'MODERATE', 3, 'N', '2024-03-03', '2024-03-10', 'CYCLE 1 DAY 3'),
  ('PT-001', 'AE', 3, 'NEUTROPENIA',   'Febrile Neutropenia',    'SEVERE',   4, 'Y', '2024-03-15', '2024-03-20', 'CYCLE 1 DAY 15'),
  ('PT-002', 'AE', 1, 'NAUSEA',        'Nausea',                 'MILD',     2, 'N', '2024-04-01', '2024-04-03', 'CYCLE 1 DAY 1'),
  ('PT-002', 'AE', 2, 'ALOPECIA',      'Hair Loss',              'MILD',     1, 'N', '2024-04-10', NULL,         'CYCLE 1 DAY 10'),
  ('PT-003', 'AE', 1, 'DIARRHEA',      'Diarrhoea',              'MODERATE', 3, 'N', '2024-05-01', '2024-05-04', 'CYCLE 1 DAY 1'),
  ('PT-003', 'AE', 2, 'VOMITING',      'Vomiting',               'SEVERE',   4, 'Y', '2024-05-06', '2024-05-08', 'CYCLE 1 DAY 6'),
  ('PT-003', 'AE', 3, 'FATIGUE',       'Fatigue',                'MODERATE', 2, 'N', '2024-05-10', '2024-05-20', 'CYCLE 2 DAY 1'),
  ('PT-004', 'AE', 1, 'NAUSEA',        'Nausea',                 'MILD',     1, 'N', '2024-06-01', '2024-06-02', 'CYCLE 1 DAY 1'),
  ('PT-005', 'AE', 1, 'NEUTROPENIA',   'Neutropenia',            'SEVERE',   3, 'N', '2024-07-01', '2024-07-10', 'CYCLE 1 DAY 1'),
  ('PT-005', 'AE', 2, 'THROMBOCYTOPENIA','Thrombocytopenia',     'MODERATE', 2, 'N', '2024-07-05', '2024-07-15', 'CYCLE 1 DAY 5')
) t(USUBJID, DOMAIN, AESEQ, AEDECOD, AETERM, AESEV, AETOXGR, AESER, AESTDTC, AEENDTC, EPOCH)
""")

con.execute("""
CREATE TABLE lb AS SELECT * FROM (VALUES
  ('PT-001', 'LB', 'VISIT 1',  'ALT',  'Alanine Aminotransferase', 28.0,  'U/L',  7.0,  56.0,  '2024-03-01'),
  ('PT-001', 'LB', 'VISIT 2',  'ALT',  'Alanine Aminotransferase', 45.0,  'U/L',  7.0,  56.0,  '2024-04-01'),
  ('PT-001', 'LB', 'VISIT 3',  'ALT',  'Alanine Aminotransferase', 102.0, 'U/L',  7.0,  56.0,  '2024-05-01'),
  ('PT-001', 'LB', 'VISIT 1',  'WBC',  'White Blood Cell Count',   5.2,   '10^9/L',4.0,  11.0, '2024-03-01'),
  ('PT-001', 'LB', 'VISIT 2',  'WBC',  'White Blood Cell Count',   2.1,   '10^9/L',4.0,  11.0, '2024-04-01'),
  ('PT-001', 'LB', 'VISIT 3',  'WBC',  'White Blood Cell Count',   1.2,   '10^9/L',4.0,  11.0, '2024-05-01'),
  ('PT-002', 'LB', 'VISIT 1',  'ALT',  'Alanine Aminotransferase', 22.0,  'U/L',  7.0,  56.0,  '2024-04-01'),
  ('PT-002', 'LB', 'VISIT 2',  'ALT',  'Alanine Aminotransferase', 30.0,  'U/L',  7.0,  56.0,  '2024-05-01'),
  ('PT-002', 'LB', 'VISIT 1',  'WBC',  'White Blood Cell Count',   6.8,   '10^9/L',4.0,  11.0, '2024-04-01'),
  ('PT-003', 'LB', 'VISIT 1',  'ALT',  'Alanine Aminotransferase', 19.0,  'U/L',  7.0,  56.0,  '2024-05-01'),
  ('PT-003', 'LB', 'VISIT 1',  'WBC',  'White Blood Cell Count',   9.1,   '10^9/L',4.0,  11.0, '2024-05-01'),
  ('PT-004', 'LB', 'VISIT 1',  'ALT',  'Alanine Aminotransferase', 33.0,  'U/L',  7.0,  56.0,  '2024-06-01'),
  ('PT-005', 'LB', 'VISIT 1',  'ALT',  'Alanine Aminotransferase', 55.0,  'U/L',  7.0,  56.0,  '2024-07-01'),
  ('PT-005', 'LB', 'VISIT 2',  'ALT',  'Alanine Aminotransferase', 120.0, 'U/L',  7.0,  56.0,  '2024-08-01')
) t(USUBJID, DOMAIN, VISIT, LBTESTCD, LBTEST, LBSTRESN, LBSTRESU, LBSTNRLO, LBSTNRHI, LBDTC)
""")

con.execute("""
CREATE TABLE rs AS SELECT * FROM (VALUES
  ('PT-001', 'RS', 'VISIT 1',  'OVRLRESP', 'PR',  'Partial Response',    'INVESTIGATOR', '2024-04-01'),
  ('PT-001', 'RS', 'VISIT 2',  'OVRLRESP', 'CR',  'Complete Response',   'INVESTIGATOR', '2024-06-01'),
  ('PT-001', 'RS', 'VISIT 3',  'OVRLRESP', 'CR',  'Complete Response',   'INVESTIGATOR', '2024-08-01'),
  ('PT-002', 'RS', 'VISIT 1',  'OVRLRESP', 'SD',  'Stable Disease',      'INVESTIGATOR', '2024-05-01'),
  ('PT-002', 'RS', 'VISIT 2',  'OVRLRESP', 'SD',  'Stable Disease',      'INVESTIGATOR', '2024-07-01'),
  ('PT-003', 'RS', 'VISIT 1',  'OVRLRESP', 'PD',  'Progressive Disease', 'INVESTIGATOR', '2024-06-01'),
  ('PT-004', 'RS', 'VISIT 1',  'OVRLRESP', 'PR',  'Partial Response',    'INVESTIGATOR', '2024-07-01'),
  ('PT-004', 'RS', 'VISIT 2',  'OVRLRESP', 'PR',  'Partial Response',    'INVESTIGATOR', '2024-09-01'),
  ('PT-005', 'RS', 'VISIT 1',  'OVRLRESP', 'SD',  'Stable Disease',      'INVESTIGATOR', '2024-08-01')
) t(USUBJID, DOMAIN, VISIT, RSTESTCD, RSSTRESC, RSDECOD, RSEVAL, RSDTC)
""")

con.execute("""
CREATE TABLE ex AS SELECT * FROM (VALUES
  ('PT-001', 'EX', 1, 'CHEMO-A', 200.0, 'mg', '2024-03-01', '2024-03-01', 'CYCLE 1 DAY 1'),
  ('PT-001', 'EX', 2, 'CHEMO-A', 200.0, 'mg', '2024-04-01', '2024-04-01', 'CYCLE 2 DAY 1'),
  ('PT-001', 'EX', 3, 'CHEMO-A', 160.0, 'mg', '2024-05-01', '2024-05-01', 'CYCLE 3 DAY 1'),
  ('PT-002', 'EX', 1, 'CHEMO-A', 200.0, 'mg', '2024-04-01', '2024-04-01', 'CYCLE 1 DAY 1'),
  ('PT-002', 'EX', 2, 'CHEMO-A', 200.0, 'mg', '2024-05-01', '2024-05-01', 'CYCLE 2 DAY 1'),
  ('PT-003', 'EX', 1, 'CHEMO-A', 200.0, 'mg', '2024-05-01', '2024-05-01', 'CYCLE 1 DAY 1'),
  ('PT-004', 'EX', 1, 'CHEMO-A', 200.0, 'mg', '2024-06-01', '2024-06-01', 'CYCLE 1 DAY 1'),
  ('PT-004', 'EX', 2, 'CHEMO-A', 200.0, 'mg', '2024-07-01', '2024-07-01', 'CYCLE 2 DAY 1'),
  ('PT-004', 'EX', 3, 'CHEMO-A', 200.0, 'mg', '2024-08-01', '2024-08-01', 'CYCLE 3 DAY 1'),
  ('PT-005', 'EX', 1, 'CHEMO-A', 200.0, 'mg', '2024-07-01', '2024-07-01', 'CYCLE 1 DAY 1')
) t(USUBJID, DOMAIN, EXSEQ, EXTRT, EXDOSE, EXDOSU, EXSTDTC, EXENDTC, EPOCH)
""")

print("=" * 60)
print("  SDTM TABLES LOADED")
print("  Domains: AE (11 rows) · LB (14 rows) · RS (9 rows) · EX (10 rows)")
print("  Patients: PT-001 through PT-005")
print("=" * 60)


# ─────────────────────────────────────────────
# SECTION 1 — Basic Exploration
# Learn: SELECT, FROM, WHERE, ORDER BY
# ─────────────────────────────────────────────
print("\n\n── SECTION 1: Basic Exploration ───────────────────────\n")

# 1A — Preview each domain
print("[ 1A ] AE domain — first 5 rows:")
print(con.execute("SELECT * FROM ae LIMIT 5").df().to_string(index=False))

print("\n[ 1B ] Distinct patients enrolled across all domains:")
result = con.execute("""
    SELECT 'AE' AS domain, COUNT(DISTINCT USUBJID) AS patients FROM ae
    UNION ALL
    SELECT 'LB', COUNT(DISTINCT USUBJID) FROM lb
    UNION ALL
    SELECT 'RS', COUNT(DISTINCT USUBJID) FROM rs
    UNION ALL
    SELECT 'EX', COUNT(DISTINCT USUBJID) FROM ex
""").df()
print(result.to_string(index=False))

print("\n[ 1C ] Serious AEs (AESER = 'Y'):")
print(con.execute("""
    SELECT USUBJID, AEDECOD, AESEV, AETOXGR, AESTDTC
    FROM ae
    WHERE AESER = 'Y'
    ORDER BY AETOXGR DESC
""").df().to_string(index=False))

# ── [ YOU DO ] ──────────────────────────────────────────────
print("\n[ YOU DO 1 ] List all Grade 3+ AEs (AETOXGR >= 3), showing")
print("             patient, term, severity, grade and start date.")
print("             Order by grade descending.\n")

# Uncomment and complete:
# result = con.execute("""
#     SELECT ??? 
#     FROM ae
#     WHERE ???
#     ORDER BY ???
# """).df()
# print(result.to_string(index=False))

# ANSWER (run to check your work):
answer_1 = con.execute("""
    SELECT USUBJID, AEDECOD, AESEV, AETOXGR, AESTDTC
    FROM ae
    WHERE AETOXGR >= 3
    ORDER BY AETOXGR DESC
""").df()
print("  → Answer:", len(answer_1), "rows returned")
print(answer_1.to_string(index=False))


# ─────────────────────────────────────────────
# SECTION 2 — Aggregation
# Learn: GROUP BY, COUNT, AVG, MAX, HAVING
# ─────────────────────────────────────────────
print("\n\n── SECTION 2: Aggregation ──────────────────────────────\n")

print("[ 2A ] AE count and max grade per patient:")
print(con.execute("""
    SELECT
        USUBJID,
        COUNT(*)            AS total_aes,
        MAX(AETOXGR)        AS max_grade,
        COUNT(CASE WHEN AESER = 'Y' THEN 1 END) AS serious_aes
    FROM ae
    GROUP BY USUBJID
    ORDER BY max_grade DESC
""").df().to_string(index=False))

print("\n[ 2B ] AE distribution by severity:")
print(con.execute("""
    SELECT AESEV, COUNT(*) AS count,
           ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct
    FROM ae
    GROUP BY AESEV
    ORDER BY count DESC
""").df().to_string(index=False))

print("\n[ 2C ] Lab abnormalities — values outside normal range:")
print(con.execute("""
    SELECT USUBJID, LBTESTCD, LBSTRESN, LBSTNRLO, LBSTNRHI,
           CASE
               WHEN LBSTRESN < LBSTNRLO THEN 'LOW'
               WHEN LBSTRESN > LBSTNRHI THEN 'HIGH'
               ELSE 'NORMAL'
           END AS flag,
           LBDTC
    FROM lb
    WHERE LBSTRESN < LBSTNRLO OR LBSTRESN > LBSTNRHI
    ORDER BY USUBJID, LBDTC
""").df().to_string(index=False))

# ── [ YOU DO ] ──────────────────────────────────────────────
print("\n[ YOU DO 2 ] For each lab test (LBTESTCD), show:")
print("             - total measurements")
print("             - how many were abnormal (outside normal range)")
print("             - the abnormality rate as a percentage\n")

# Uncomment and complete:
# result = con.execute("""
#     SELECT
#         LBTESTCD,
#         COUNT(*) AS total,
#         COUNT(CASE WHEN ??? THEN 1 END) AS abnormal,
#         ROUND(??? * 100.0 / COUNT(*), 1) AS abnormal_pct
#     FROM lb
#     GROUP BY LBTESTCD
# """).df()
# print(result.to_string(index=False))

answer_2 = con.execute("""
    SELECT
        LBTESTCD,
        COUNT(*) AS total,
        COUNT(CASE WHEN LBSTRESN < LBSTNRLO OR LBSTRESN > LBSTNRHI THEN 1 END) AS abnormal,
        ROUND(COUNT(CASE WHEN LBSTRESN < LBSTNRLO OR LBSTRESN > LBSTNRHI THEN 1 END) * 100.0 / COUNT(*), 1) AS abnormal_pct
    FROM lb
    GROUP BY LBTESTCD
""").df()
print("  → Answer:")
print(answer_2.to_string(index=False))


# ─────────────────────────────────────────────
# SECTION 3 — Joins Across Domains
# Learn: JOIN, LEFT JOIN, cross-domain analysis
# ─────────────────────────────────────────────
print("\n\n── SECTION 3: Joins Across Domains ────────────────────\n")

print("[ 3A ] Patients with Grade 3+ AE AND their tumor response:")
print(con.execute("""
    SELECT DISTINCT
        ae.USUBJID,
        MAX(ae.AETOXGR)     AS max_ae_grade,
        rs.RSSTRESC         AS best_response
    FROM ae
    JOIN (
        SELECT USUBJID,
               RSSTRESC,
               ROW_NUMBER() OVER (
                   PARTITION BY USUBJID
                   ORDER BY CASE RSSTRESC
                       WHEN 'CR' THEN 1 WHEN 'PR' THEN 2
                       WHEN 'SD' THEN 3 WHEN 'PD' THEN 4
                       ELSE 5 END
               ) AS rn
        FROM rs
    ) rs ON ae.USUBJID = rs.USUBJID AND rs.rn = 1
    WHERE ae.AETOXGR >= 3
    GROUP BY ae.USUBJID, rs.RSSTRESC
    ORDER BY max_ae_grade DESC
""").df().to_string(index=False))

print("\n[ 3B ] Dose reductions — patients who received less than 200mg:")
print(con.execute("""
    SELECT
        ex.USUBJID,
        ex.EXSEQ       AS cycle,
        ex.EXDOSE      AS dose_mg,
        CASE WHEN ex.EXDOSE < 200 THEN 'REDUCED' ELSE 'FULL' END AS dose_status,
        MAX(ae.AETOXGR) AS max_ae_grade_at_cycle
    FROM ex
    LEFT JOIN ae
        ON ex.USUBJID = ae.USUBJID
        AND ae.EPOCH = ex.EPOCH
    GROUP BY ex.USUBJID, ex.EXSEQ, ex.EXDOSE
    ORDER BY ex.USUBJID, ex.EXSEQ
""").df().to_string(index=False))

# ── [ YOU DO ] ──────────────────────────────────────────────
print("\n[ YOU DO 3 ] Build a patient summary table joining all 4 domains.")
print("             For each patient show:")
print("             - total AEs")
print("             - max AE grade")
print("             - number of cycles received (from EX)")
print("             - best tumor response (from RS)")
print("             - any lab abnormality flag (Y/N from LB)\n")

answer_3 = con.execute("""
    SELECT
        ae_sum.USUBJID,
        ae_sum.total_aes,
        ae_sum.max_grade,
        ex_sum.cycles,
        rs_best.best_response,
        CASE WHEN lb_flag.USUBJID IS NOT NULL THEN 'Y' ELSE 'N' END AS has_lab_abnormality
    FROM (
        SELECT USUBJID, COUNT(*) AS total_aes, MAX(AETOXGR) AS max_grade
        FROM ae GROUP BY USUBJID
    ) ae_sum
    LEFT JOIN (
        SELECT USUBJID, MAX(EXSEQ) AS cycles FROM ex GROUP BY USUBJID
    ) ex_sum ON ae_sum.USUBJID = ex_sum.USUBJID
    LEFT JOIN (
        SELECT USUBJID,
               FIRST_VALUE(RSSTRESC) OVER (
                   PARTITION BY USUBJID
                   ORDER BY CASE RSSTRESC
                       WHEN 'CR' THEN 1 WHEN 'PR' THEN 2
                       WHEN 'SD' THEN 3 WHEN 'PD' THEN 4 ELSE 5 END
               ) AS best_response
        FROM rs
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY USUBJID
            ORDER BY CASE RSSTRESC
                WHEN 'CR' THEN 1 WHEN 'PR' THEN 2
                WHEN 'SD' THEN 3 WHEN 'PD' THEN 4 ELSE 5 END
        ) = 1
    ) rs_best ON ae_sum.USUBJID = rs_best.USUBJID
    LEFT JOIN (
        SELECT DISTINCT USUBJID FROM lb
        WHERE LBSTRESN < LBSTNRLO OR LBSTRESN > LBSTNRHI
    ) lb_flag ON ae_sum.USUBJID = lb_flag.USUBJID
    ORDER BY ae_sum.USUBJID
""").df()
print("  → Answer: patient summary across all 4 domains")
print(answer_3.to_string(index=False))


# ─────────────────────────────────────────────
# SECTION 4 — Window Functions
# Learn: ROW_NUMBER, LAG, OVER PARTITION BY
# These will be your dbt model patterns
# ─────────────────────────────────────────────
print("\n\n── SECTION 4: Window Functions ─────────────────────────\n")

print("[ 4A ] Lab trends over time — ALT values with change from previous visit:")
print(con.execute("""
    SELECT
        USUBJID,
        VISIT,
        LBTESTCD,
        LBSTRESN                                           AS value,
        LAG(LBSTRESN) OVER (
            PARTITION BY USUBJID, LBTESTCD
            ORDER BY LBDTC
        )                                                  AS prev_value,
        ROUND(LBSTRESN - LAG(LBSTRESN) OVER (
            PARTITION BY USUBJID, LBTESTCD
            ORDER BY LBDTC
        ), 1)                                              AS change,
        LBDTC
    FROM lb
    WHERE LBTESTCD = 'ALT'
    ORDER BY USUBJID, LBDTC
""").df().to_string(index=False))

print("\n[ 4B ] Tumor response sequence — RECIST over time per patient:")
print(con.execute("""
    SELECT
        USUBJID,
        VISIT,
        RSSTRESC,
        ROW_NUMBER() OVER (PARTITION BY USUBJID ORDER BY RSDTC) AS assessment_num,
        LAG(RSSTRESC)  OVER (PARTITION BY USUBJID ORDER BY RSDTC) AS prev_response
    FROM rs
    ORDER BY USUBJID, RSDTC
""").df().to_string(index=False))

# ── [ YOU DO ] ──────────────────────────────────────────────
print("\n[ YOU DO 4 ] Find patients whose ALT value DOUBLED between visits.")
print("             Show patient, visit, current value, previous value, and fold change.\n")

answer_4 = con.execute("""
    WITH alt_trend AS (
        SELECT
            USUBJID, VISIT, LBSTRESN AS current_val,
            LAG(LBSTRESN) OVER (PARTITION BY USUBJID ORDER BY LBDTC) AS prev_val,
            LBDTC
        FROM lb WHERE LBTESTCD = 'ALT'
    )
    SELECT
        USUBJID, VISIT,
        current_val, prev_val,
        ROUND(current_val / prev_val, 2) AS fold_change
    FROM alt_trend
    WHERE prev_val IS NOT NULL
      AND current_val >= prev_val * 2
    ORDER BY fold_change DESC
""").df()
print("  → Answer: ALT doublings detected")
print(answer_4.to_string(index=False))


# ─────────────────────────────────────────────
# SECTION 5 — Protocol Rule Validation
# This is what your GX expectations will check
# Learn: CASE, QUALIFY, data quality patterns
# ─────────────────────────────────────────────
print("\n\n── SECTION 5: Protocol Rule Validation ─────────────────\n")

print("[ 5A ] RULE-001 — AETOXGR must be 1–5 (detect out-of-range):")
violations = con.execute("""
    SELECT USUBJID, AESEQ, AEDECOD, AETOXGR,
           'AETOXGR out of range' AS rule_violated
    FROM ae
    WHERE AETOXGR NOT BETWEEN 1 AND 5
""").df()
print(f"  Violations found: {len(violations)}")
print("  (0 expected — your data is clean here)")

print("\n[ 5B ] RULE-002 — AESER must be Y or N only:")
violations = con.execute("""
    SELECT USUBJID, AESEQ, AESER,
           'Invalid AESER value' AS rule_violated
    FROM ae WHERE AESER NOT IN ('Y', 'N')
""").df()
print(f"  Violations found: {len(violations)}")

print("\n[ 5C ] RULE-003 — Every AE patient must have exposure (EX) data:")
print(con.execute("""
    SELECT ae.USUBJID,
           COUNT(DISTINCT ae.AESEQ) AS ae_count,
           COUNT(DISTINCT ex.EXSEQ) AS ex_cycles,
           CASE WHEN MAX(ex.EXSEQ) IS NULL THEN 'MISSING EXPOSURE' ELSE 'OK' END AS status
    FROM ae
    LEFT JOIN ex ON ae.USUBJID = ex.USUBJID
    GROUP BY ae.USUBJID
    ORDER BY ae.USUBJID
""").df().to_string(index=False))

print("\n[ 5D ] RULE-004 — Patients with PD response should have no further dosing:")
print(con.execute("""
    SELECT rs.USUBJID, rs.RSDTC AS pd_date, rs.RSSTRESC,
           ex.EXSTDTC AS dose_after_pd, ex.EXSEQ
    FROM rs
    JOIN ex ON rs.USUBJID = ex.USUBJID
           AND ex.EXSTDTC > rs.RSDTC
    WHERE rs.RSSTRESC = 'PD'
""").df().to_string(index=False))

# ── [ YOU DO ] ──────────────────────────────────────────────
print("\n[ YOU DO 5 ] Write a RULE-005 check:")
print("             Lab abnormalities (LBSTRESN outside range) must trigger")
print("             an AE record for that patient in the same EPOCH/cycle.")
print("             Identify patients with a lab abnormality but no corresponding AE.\n")
print("             Hint: use a LEFT JOIN from lb (abnormal rows) to ae on USUBJID\n")

answer_5 = con.execute("""
    SELECT DISTINCT lb.USUBJID,
           lb.LBTESTCD, lb.LBSTRESN, lb.LBDTC,
           CASE WHEN ae.USUBJID IS NULL THEN 'MISSING AE — possible under-reporting' ELSE 'AE EXISTS' END AS status
    FROM lb
    LEFT JOIN ae ON lb.USUBJID = ae.USUBJID
    WHERE lb.LBSTRESN < lb.LBSTNRLO OR lb.LBSTRESN > lb.LBSTNRHI
    ORDER BY lb.USUBJID, lb.LBDTC
""").df()
print("  → Answer:")
print(answer_5.to_string(index=False))


# ─────────────────────────────────────────────
# SECTION 6 — Pandas Integration
# Learn: .df(), .fetchdf(), query a DataFrame
# This is how dbt-duckdb works under the hood
# ─────────────────────────────────────────────
print("\n\n── SECTION 6: DuckDB ↔ Pandas Integration ─────────────\n")

# Pull a result into pandas, transform it, then query it back from DuckDB
print("[ 6A ] Pull AE data into pandas, add a computed column, query it back:")
ae_df = con.execute("SELECT * FROM ae").df()
ae_df["DURATION_DAYS"] = pd.to_datetime(
    ae_df["AEENDTC"], errors="coerce"
) - pd.to_datetime(ae_df["AESTDTC"], errors="coerce")
ae_df["DURATION_DAYS"] = ae_df["DURATION_DAYS"].dt.days

# DuckDB can query the pandas DataFrame directly — no re-import needed
print(con.execute("""
    SELECT USUBJID, AEDECOD, AETOXGR, DURATION_DAYS
    FROM ae_df
    WHERE DURATION_DAYS IS NOT NULL
    ORDER BY DURATION_DAYS DESC
    LIMIT 6
""").df().to_string(index=False))

print("\n[ 6B ] Export a query result to CSV (as your dbt model output would):")
summary = con.execute("""
    SELECT USUBJID,
           COUNT(*) AS total_aes,
           MAX(AETOXGR) AS max_grade,
           SUM(CASE WHEN AESER='Y' THEN 1 ELSE 0 END) AS serious_count
    FROM ae GROUP BY USUBJID ORDER BY USUBJID
""").df()
summary.to_csv("D:/uday/python/validation_framework/patient_summary.csv", index=False)
print("  Exported to D:/uday/python/validation_framework/patient_summary.csv")

# Read it back via DuckDB — direct CSV query, no pandas needed
print("\n[ 6C ] Query the CSV file directly — no import needed:")
print(con.execute("SELECT * FROM 'D:/uday/python/validation_framework/patient_summary.csv'").df().to_string(index=False))


print("\n\n" + "=" * 60)
print("  EXERCISE COMPLETE")
print("=" * 60)
print("""
What you practiced:
  ✓  Basic SELECT / WHERE / ORDER BY on SDTM domains
  ✓  GROUP BY aggregation with COUNT, MAX, CASE
  ✓  Cross-domain JOINs (AE ↔ RS ↔ EX ↔ LB)
  ✓  Window functions — LAG, ROW_NUMBER, PARTITION BY
  ✓  Protocol rule validation queries (your future GX expectations)
  ✓  DuckDB ↔ Pandas integration
  ✓  Direct CSV query without any import

Next step → Phase 2: dbt
  Turn each of these SELECT statements into a dbt model.
  The staging models (stg_ae, stg_lb, stg_rs, stg_ex)
  will be thin wrappers that clean and rename columns.
  The validation queries in Section 5 become your schema tests.
""")

con.close()