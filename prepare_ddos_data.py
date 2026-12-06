"""Prepare and report the CICIoT2023 binary DDoS datasets.

This orchestrator does NOT reimplement preprocessing. It runs the existing,
tested pipeline scripts in order and then prints a BENIGN/DDoS before/after
report. The original raw files in ``MERGED_CSV/`` are never modified.

Pipeline (existing scripts):
1. security/prepared_dataset.py  -> data/prepared_dataset.csv (cleaned, text labels)
2. create_independent_test.py    -> data/training_pool.csv + data/independent_test.csv
3. distribute_iot_clients.py     -> CLIENT_DATA/iot_client_1..5.csv (non-IID)

Run with --report-only to just print statistics from the already-prepared files.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from data_config import CLIENT_DIR, PREPROCESSING_STATS_FILE
from preprocess import save_preprocessing_stats

PROJECT_DIR = Path(__file__).resolve().parent


def run_step(script_path, description):
    print(f"\n=== {description} ===")
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(PROJECT_DIR),
    )
    if result.returncode != 0:
        raise SystemExit(f"Step failed: {description}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Only report statistics from existing prepared files.",
    )
    args = parser.parse_args()

    if not args.report_only:
        run_step(PROJECT_DIR / "security" / "prepared_dataset.py",
                 "1/3 Clean and combine raw CICIoT2023 files")
        run_step(PROJECT_DIR / "create_independent_test.py",
                 "2/3 Split into training pool and independent test set")
        run_step(PROJECT_DIR / "distribute_iot_clients.py",
                 "3/3 Create five non-IID client datasets")

    stats = save_preprocessing_stats()
    print("\n=== BENIGN / DDoS report (after preprocessing) ===")
    print(json.dumps(stats, indent=2))
    print(f"\nSaved statistics to {PREPROCESSING_STATS_FILE}")


if __name__ == "__main__":
    main()