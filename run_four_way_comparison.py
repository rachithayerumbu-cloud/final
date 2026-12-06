"""Run the four required experiments on one held-out test set and save metrics.

A. Centralized baseline (Random Forest)
B. Standard FedAvg (no defense, no energy policy)
C. FedAvg + security defense
D. FedAvg + security defense + energy-aware selection

This script only *calls* existing functions. It does not change the dashboard,
the model logic, or any dataset. Results are written to a new CSV so no
previous experiment output is overwritten.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix

from federated_learning import (
    calculate_metrics,
    prepare_data,
    run_federated_experiment,
    RANDOM_SEED,
)
from energy_config import CLIENT_CONFIG
from security.baseline import TEST_FILE, TRAIN_FILE, load_data

PROJECT_DIR = Path(__file__).resolve().parent

COMPARISON_FIELDS = [
    "Experiment",
    "Accuracy",
    "Precision",
    "Recall",
    "F1_Score",
    "False_Positive_Rate",
    "Estimated_Energy_Used",
    "Communication_Rounds",
    "Total_Participations",
    "Test_Records",
]


def run_centralized_baseline():
    """Experiment A: centralized Random Forest on the same test split.

    Uses the same held-out test file as the federated experiments. The Random
    Forest does not require feature scaling, so it trains on the raw features
    exactly like security/baseline.py.
    """
    X_train, y_train = load_data(TRAIN_FILE)
    X_test, y_test = load_data(TEST_FILE)
    if list(X_train.columns) != list(X_test.columns):
        raise ValueError("Baseline train/test feature columns differ.")

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=RANDOM_SEED,
        n_jobs=-1,
        class_weight="balanced",
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    metrics = calculate_metrics(y_test, predictions)
    matrix = confusion_matrix(y_test, predictions, labels=[0, 1])
    return metrics, matrix, int(len(y_test))


def summarize_federated(result):
    """Pull final metrics, participation energy, and round counts.

    Energy is the training + communication energy that the participation policy
    directly controls (inference energy is a separate, equal test workload for
    every approach and is excluded so the comparison is fair).
    """
    metrics = result["final_metrics"]
    participation_rows = result.get("participation_rows", [])
    total_energy = sum(
        row.get("Training_Energy_Used", 0.0)
        + row.get("Communication_Energy_Used", 0.0)
        for row in participation_rows
    )
    total_participations = sum(
        row.get("Participating_Clients", 0) for row in result["round_metrics"]
    )
    rounds = len(result["round_metrics"])
    return metrics, total_energy, rounds, total_participations


def standard_fl_energy_estimate(rounds):
    """Simulated energy standard FedAvg would use (all clients, every round).

    Standard FedAvg has no energy policy, so every client participates in every
    round. This is a simulated estimate of the training + communication energy
    that policy would consume, for comparison against the energy-aware run.
    """
    per_round = sum(
        config["training_cost"] + config["communication_cost"]
        for config in CLIENT_CONFIG.values()
    )
    return per_round * rounds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rounds",
        type=int,
        default=5,
        help="Communication rounds for each federated experiment (1-50).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_DIR / "four_way_comparison.csv",
        help="New CSV path for the comparison table.",
    )
    args = parser.parse_args()

    if not 1 <= args.rounds <= 50:
        parser.error("--rounds must be between 1 and 50.")

    output_path = args.output.resolve()
    if output_path.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing file: {output_path}. "
            "Choose a new path with --output."
        )

    print("Loading client training data and the independent test set...")
    client_data, X_test, y_test = prepare_data()

    print("\nClient training distributions (non-IID check):")
    for client_id, (_, y_client) in enumerate(client_data, start=1):
        normal = int((y_client == 0).sum())
        ddos = int((y_client == 1).sum())
        total = len(y_client)
        print(
            f"  Client {client_id}: Normal={normal}, DDoS={ddos}, "
            f"Total={total}, DDoS%={100.0 * ddos / total:.1f}"
        )

    rows = []

    # Experiment A: centralized baseline
    print("\n[A] Centralized baseline (Random Forest)...")
    baseline_metrics, baseline_matrix, baseline_test_n = run_centralized_baseline()
    rows.append(
        {
            "Experiment": "A. Centralized baseline",
            **{key: baseline_metrics[key] for key in COMPARISON_FIELDS[1:5]},
            "False_Positive_Rate": baseline_metrics["False_Positive_Rate"],
            "Estimated_Energy_Used": 0.0,
            "Communication_Rounds": 0,
            "Total_Participations": 0,
            "Test_Records": baseline_test_n,
        }
    )
    print("  Confusion matrix:\n", baseline_matrix)

    # Experiment B: standard FedAvg (no defense, no energy policy)
    print("\n[B] Standard FedAvg (defense off, energy off)...")
    result_b = run_federated_experiment(
        client_data,
        X_test,
        y_test,
        energy_aware=False,
        track_energy=False,
        defense_enabled=False,
        rounds=args.rounds,
    )
    metrics_b, _, rounds_b, part_b = summarize_federated(result_b)
    rows.append(
        {
            "Experiment": "B. Standard FedAvg",
            **{key: metrics_b[key] for key in COMPARISON_FIELDS[1:5]},
            "False_Positive_Rate": metrics_b["False_Positive_Rate"],
            "Estimated_Energy_Used": standard_fl_energy_estimate(rounds_b),
            "Communication_Rounds": rounds_b,
            "Total_Participations": part_b,
            "Test_Records": int(len(y_test)),
        }
    )

    # Experiment C: FedAvg + security defense
    print("\n[C] FedAvg + security defense (energy off)...")
    result_c = run_federated_experiment(
        client_data,
        X_test,
        y_test,
        energy_aware=False,
        track_energy=False,
        defense_enabled=True,
        rounds=args.rounds,
    )
    metrics_c, _, rounds_c, part_c = summarize_federated(result_c)
    rows.append(
        {
            "Experiment": "C. FedAvg + security defense",
            **{key: metrics_c[key] for key in COMPARISON_FIELDS[1:5]},
            "False_Positive_Rate": metrics_c["False_Positive_Rate"],
            "Estimated_Energy_Used": standard_fl_energy_estimate(rounds_c),
            "Communication_Rounds": rounds_c,
            "Total_Participations": part_c,
            "Test_Records": int(len(y_test)),
        }
    )

    # Experiment D: FedAvg + security defense + energy-aware selection
    print("\n[D] FedAvg + security defense + energy-aware selection...")
    result_d = run_federated_experiment(
        client_data,
        X_test,
        y_test,
        energy_aware=True,
        track_energy=True,
        defense_enabled=True,
        rounds=args.rounds,
    )
    metrics_d, energy_d, rounds_d, part_d = summarize_federated(result_d)
    rows.append(
        {
            "Experiment": "D. FedAvg + security + energy-aware",
            **{key: metrics_d[key] for key in COMPARISON_FIELDS[1:5]},
            "False_Positive_Rate": metrics_d["False_Positive_Rate"],
            "Estimated_Energy_Used": energy_d,
            "Communication_Rounds": rounds_d,
            "Total_Participations": part_d,
            "Test_Records": int(len(y_test)),
        }
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COMPARISON_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print("\n=== Four-way comparison (same independent test set) ===")
    print(
        f"{'Experiment':40s} {'Acc':>7s} {'Prec':>7s} {'Recall':>7s} "
        f"{'F1':>7s} {'FPR':>7s} {'Energy':>8s} {'Parts':>6s}"
    )
    for row in rows:
        print(
            f"{row['Experiment']:40s} "
            f"{row['Accuracy']:7.4f} {row['Precision']:7.4f} "
            f"{row['Recall']:7.4f} {row['F1_Score']:7.4f} "
            f"{row['False_Positive_Rate']:7.4f} "
            f"{row['Estimated_Energy_Used']:8.2f} "
            f"{row['Total_Participations']:6d}"
        )
    print(f"\nSaved comparison table to: {output_path}")


if __name__ == "__main__":
    main()