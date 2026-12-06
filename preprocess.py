"""Preprocessing helpers for the IoT DDoS Guard project.

Thin wrapper around the existing, tested data functions in
``federated_learning.py`` and ``security/baseline.py``. It does not change the
preprocessing logic; it only exposes it under the filename the team expects and
adds a small statistics reporter.

Key guarantees already enforced by the wrapped functions:
- The test set is loaded from a separate file and is never used to fit the
  scaler (scaler is fit on training data only).
- Labels are validated to be exactly 0 (BENIGN) and 1 (DDoS).
- Missing and infinite feature values are dropped.
"""

import json

from federated_learning import load_dataset, prepare_data
from security.baseline import load_data
from data_config import (
    CLIENT_DIR,
    INDEPENDENT_TEST_FILE,
    PREPROCESSING_STATS_FILE,
    TRAIN_POOL_FILE,
)


def load_training_and_test():
    """Return (X_train_df, y_train, X_test_df, y_test) from the split files."""
    X_train, y_train = load_data(TRAIN_POOL_FILE)
    X_test, y_test = load_data(INDEPENDENT_TEST_FILE)
    return X_train, y_train, X_test, y_test


def prepare_federated_data(include_preprocessor=False):
    """Return the five scaled non-IID clients plus the scaled test set.

    This is exactly ``federated_learning.prepare_data`` (scaler fit on the
    training clients only), re-exported for convenience.
    """
    return prepare_data(include_preprocessor=include_preprocessor)


def build_preprocessing_stats():
    """Compute BENIGN/DDoS counts before and after cleaning from saved files."""
    stats = {"clients": {}, "totals": {}}

    total_normal = total_ddos = 0
    for client_id in range(1, 6):
        X, y = load_dataset(CLIENT_DIR / f"iot_client_{client_id}.csv")
        normal = int((y == 0).sum())
        ddos = int((y == 1).sum())
        stats["clients"][f"client{client_id}"] = {
            "benign": normal,
            "ddos": ddos,
            "total": int(len(y)),
            "ddos_percent": round(100.0 * ddos / len(y), 2),
        }
        total_normal += normal
        total_ddos += ddos

    X_train, y_train = load_data(TRAIN_POOL_FILE)
    X_test, y_test = load_data(INDEPENDENT_TEST_FILE)

    stats["totals"] = {
        "train_pool": {
            "benign": int((y_train == 0).sum()),
            "ddos": int((y_train == 1).sum()),
            "total": int(len(y_train)),
        },
        "independent_test": {
            "benign": int((y_test == 0).sum()),
            "ddos": int((y_test == 1).sum()),
            "total": int(len(y_test)),
        },
        "client_totals": {
            "benign": total_normal,
            "ddos": total_ddos,
            "total": total_normal + total_ddos,
        },
        "feature_count": int(X_train.shape[1]),
    }
    return stats


def save_preprocessing_stats(output_path=PREPROCESSING_STATS_FILE):
    """Write the preprocessing statistics to JSON and return the dict."""
    stats = build_preprocessing_stats()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(stats, handle, indent=2)
    return stats


if __name__ == "__main__":
    stats = save_preprocessing_stats()
    print(json.dumps(stats, indent=2))
    print(f"\nSaved preprocessing statistics to {PREPROCESSING_STATS_FILE}")