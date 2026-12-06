"""Security defense for federated client updates.

Thin re-export layer around the tested implementation in ``security/defense.py``.
The real logic (validation, clipping, peer z-score, robust aggregation) lives
there; this file only groups the public names under the filename the team
expects.

The defense treats a large-norm or direction-conflicting update as *suspicious
evidence*, not proof of malice. It does not guarantee security; document its
assumptions and limitations in the report.
"""

from security.defense import (
    assess_update,
    clip_update,
    coordinate_wise_median,
    coordinate_wise_trimmed_mean,
    defend_update,
    robust_aggregate,
    validate_update,
)

__all__ = [
    "validate_update",
    "clip_update",
    "defend_update",
    "assess_update",
    "robust_aggregate",
    "coordinate_wise_median",
    "coordinate_wise_trimmed_mean",
]