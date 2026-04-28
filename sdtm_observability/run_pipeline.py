"""
run_pipeline.py
───────────────
One-command pipeline runner for the SDTM observability stack.
Chains: data generation → dbt run → dbt test → GX checkpoint → edr report

Run: python run_pipeline.py
     python run_pipeline.py --target prod    (BigQuery)
     python run_pipeline.py --skip-data      (skip CSV generation)
"""

import subprocess
import sys
import argparse
from datetime import datetime

def run(cmd, label):
    print(f"\n{'─'*50}")
    print(f"  {label}")
    print(f"{'─'*50}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"\n  FAILED: {label}")
        sys.exit(result.returncode)
    print(f"  PASSED: {label}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default='dev', help='dbt target: dev or prod')
    parser.add_argument('--skip-data', action='store_true', help='Skip CSV generation')
    args = parser.parse_args()

    target_flag = f"--target {args.target}"
    start = datetime.now()

    print(f"\n{'='*50}")
    print(f"  SDTM OBSERVABILITY PIPELINE")
    print(f"  Target: {args.target}  |  {start.strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}")

    if not args.skip_data:
        run("python scripts/generate_sdtm_data.py",
            "Step 1 — Generate SDTM CSV data")

    run(f"dbt deps",
        "Step 2 — Install dbt packages")

    run(f"dbt run {target_flag}",
        "Step 3 — Build dbt models")

    run(f"dbt test {target_flag}",
        "Step 4 — Run dbt schema tests")

    run(f"dbt docs generate {target_flag}",
        "Step 5 — Generate dbt lineage docs")

    # GX checkpoint (Phase 3 — add after setting up GX)
    # run("great_expectations checkpoint run sdtm_checkpoint",
    #     "Step 6 — Run Great Expectations checkpoint")

    # Elementary report (Phase 4 — add after setting up Elementary)
    # run("edr report", "Step 7 — Generate Elementary observability report")

    elapsed = (datetime.now() - start).seconds
    print(f"\n{'='*50}")
    print(f"  PIPELINE COMPLETE  ({elapsed}s)")
    print(f"  dbt docs: run 'dbt docs serve' to view lineage")
    print(f"{'='*50}\n")

if __name__ == '__main__':
    main()
