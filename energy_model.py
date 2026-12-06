"""Energy model for the five simulated IoT clients.

Thin re-export layer around the existing, tested energy modules so the team can
find the energy logic under one name. The implementations live in:

- ``energy_config`` — initial energy, per-client training/communication costs,
  minimum threshold.
- ``energy_simulator`` — create/charge energy state and per-round costs.
- ``energy_aware_selection`` — energy-aware client selection.

IMPORTANT: All energy values are simulated percentages of a client battery
capacity, NOT physical measurements from real IoT hardware.
"""

from energy_config import (
    CLIENT_CONFIG,
    ENERGY_UNIT,
    MAX_CLIENTS_PER_ROUND,
    MINIMUM_ENERGY_THRESHOLD,
)
from energy_simulator import (
    charge_energy_costs,
    charge_clients,
    create_energy_state,
    get_inference_cost,
    get_round_cost,
)
from energy_aware_selection import select_clients

__all__ = [
    "CLIENT_CONFIG",
    "ENERGY_UNIT",
    "MAX_CLIENTS_PER_ROUND",
    "MINIMUM_ENERGY_THRESHOLD",
    "create_energy_state",
    "charge_clients",
    "charge_energy_costs",
    "get_round_cost",
    "get_inference_cost",
    "select_clients",
]