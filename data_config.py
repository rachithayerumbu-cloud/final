"""Central data configuration for the IoT DDoS Guard project.

This module does NOT reimplement anything. It gathers the paths and constants
that already live in the existing scripts so the team has one obvious place to
look. Import from here in new code; keep using the original modules for logic.
"""

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

# Reuse the exact constants already defined by the existing pipeline.
from create_independent_test import (  # noqa: E402
    LABEL_COLUMN,
    RANDOM_SEED,
    TEST_SIZE,
)
from distribute_iot_clients import CLIENT_DISTRIBUTION  # noqa: E402
from federated_learning import (  # noqa: E402
    CLIENT_DIR,
    LOCAL_EPOCHS,
    NUMBER_OF_CLIENTS,
    ROUNDS,
    TEST_FILE,
)

# Derived paths (kept consistent with the existing scripts).
DATA_DIR = PROJECT_DIR / "data"
MERGED_DIR = PROJECT_DIR / "MERGED_CSV"
TRAIN_POOL_FILE = DATA_DIR / "training_pool.csv"
PREPARED_FILE = DATA_DIR / "prepared_dataset.csv"
INDEPENDENT_TEST_FILE = DATA_DIR / "independent_test.csv"
PREPROCESSING_STATS_FILE = DATA_DIR / "preprocessing_stats.json"

# Binary label mapping used across the project (BENIGN = 0, DDoS = 1).
LABEL_MAPPING = {
    "benign": 0,
    "normal": 0,
    "0": 0,
    "ddos": 1,
    "1": 1,
}


__all__ = [
    "PROJECT_DIR",
    "DATA_DIR",
    "MERGED_DIR",
    "CLIENT_DIR",
    "TRAIN_POOL_FILE",
    "PREPARED_FILE",
    "INDEPENDENT_TEST_FILE",
    "TEST_FILE",
    "PREPROCESSING_STATS_FILE",
    "LABEL_COLUMN",
    "LABEL_MAPPING",
    "RANDOM_SEED",
    "TEST_SIZE",
    "CLIENT_DISTRIBUTION",
    "NUMBER_OF_CLIENTS",
    "ROUNDS",
    "LOCAL_EPOCHS",
]