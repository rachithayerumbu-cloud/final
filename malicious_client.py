"""Malicious-client simulation for the federated DDoS project.

Thin re-export layer. Two genuinely different attack simulations are available:

1. ``create_model_update`` / ``create_malicious_update`` — a synthetic
   sign-flipped, amplified update vector (from ``security/malicious_client.py``).
2. ``create_poisoned_client_data`` — a controlled LABEL-FLIPPING attack applied
   to a real client's training labels (from ``federated_learning.py``). This is
   the attack used in the experiments because it produces genuine poisoned
   updates through normal local training.
"""

from security.malicious_client import (
    create_malicious_update,
    create_model_update,
)
from federated_learning import create_poisoned_client_data

__all__ = [
    "create_model_update",
    "create_malicious_update",
    "create_poisoned_client_data",
]