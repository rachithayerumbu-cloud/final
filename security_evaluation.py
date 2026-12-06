"""Summarize security-defense experiment results.

Reads a poisoning-results CSV (produced by
``federated_learning.py --poisoning-experiment``) and prints/returns a compact
summary: per-configuration final accuracy and the defense decisions recorded for
the malicious client. No values are invented; only what is in the CSV is shown.
"""

import argparse
import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent


def summarize_poisoning_results(csv_path):
    """Return a per-configuration summary dict from a poisoning CSV."""
    rows = []
    with Path(csv_path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    summary = {}
    for row in rows:
        config = row["Configuration"]
        entry = summary.setdefault(
            config,
            {"rounds": 0, "last_accuracy": None, "decisions": set()},
        )
        entry["rounds"] += 1
        entry["last_accuracy"] = float(row["Accuracy"])
        entry["decisions"].add(row["Defense_Decision"])

    for entry in summary.values():
        entry["decisions"] = sorted(entry["decisions"])
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "csv_path",
        nargs="?",
        default=str(PROJECT_DIR / "poisoning_robust_run.csv"),
        help="Poisoning results CSV to summarize.",
    )
    args = parser.parse_args()

    summary = summarize_poisoning_results(args.csv_path)
    print(f"Security defense summary for: {args.csv_path}\n")
    for config, entry in summary.items():
        print(f"  {config}")
        print(f"    rounds={entry['rounds']}, final_accuracy={entry['last_accuracy']:.4f}")
        print(f"    defense_decisions={entry['decisions']}")


if __name__ == "__main__":
    main()