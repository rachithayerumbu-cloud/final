"""Aggregation strategies for federated learning.

Thin re-export layer so the team can find the aggregation logic under one name.
The actual implementations live in the tested modules:

- ``federated_learning.average_client_models`` — size-weighted FedAvg.
- ``security.defense.robust_aggregate`` — coordinate-wise median / trimmed mean.

Nothing here reimplements the math; it only groups the public names.
"""

from federated_learning import average_client_models
from security.defense import (
    coordinate_wise_median,
    coordinate_wise_trimmed_mean,
    robust_aggregate,
)

__all__ = [
    "average_client_models",
    "robust_aggregate",
    "coordinate_wise_median",
    "coordinate_wise_trimmed_mean",
]