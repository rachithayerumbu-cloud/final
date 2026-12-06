"""Track configurable simulated energy budgets for IoT clients."""

import math
from typing import Dict, List, Mapping

import numpy as np

from energy_config import (
    CLIENT_CONFIG,
    ENERGY_UNIT,
    MINIMUM_ENERGY_THRESHOLD,
)


EnergyState = Dict[str, float]
ClientConfigs = Mapping[str, Mapping[str, float]]

# Reference workload used to normalise the per-client configured costs so a
# "typical" client consumes roughly its configured training/communication cost.
REFERENCE_SAMPLES = 15000.0
REFERENCE_EPOCHS = 3.0
REFERENCE_FEATURES = 37.0


def create_energy_state(
    client_configs: ClientConfigs = CLIENT_CONFIG,
) -> EnergyState:
    """Create a fresh copy of each client's configured starting balance."""
    return {
        client_id: info.get("initial_remaining_energy", info["initial_energy"])
        for client_id, info in client_configs.items()
    }


def get_round_cost(
    client_id: str,
    client_configs: ClientConfigs = CLIENT_CONFIG,
) -> float:
    """Estimate one client's local training and update communication cost."""
    if client_id not in client_configs:
        raise ValueError(f"Unknown client: {client_id}")

    info = client_configs[client_id]
    return info["training_cost"] + info["communication_cost"]


def get_inference_cost(
    client_id: str,
    inference_records: int,
    training_records: int,
    client_configs: ClientConfigs = CLIENT_CONFIG,
) -> float:
    """Estimate inference energy from the client's configured training cost.

    The simulation assumes energy scales linearly with processed records and
    uses one training-cost unit per local training dataset as its reference.
    """
    if client_id not in client_configs:
        raise ValueError(f"Unknown client: {client_id}")
    if isinstance(inference_records, bool) or inference_records < 0:
        raise ValueError("Inference record count cannot be negative.")
    if isinstance(training_records, bool) or training_records <= 0:
        raise ValueError("Training record count must be positive.")

    return (
        client_configs[client_id]["training_cost"]
        * inference_records
        / training_records
    )


def derive_operating_conditions(seed, client_configs: ClientConfigs = CLIENT_CONFIG):
    """Draw per-client processing/communication conditions from a simulation seed.

    The same seed always yields the same conditions (reproducible), while a new
    seed produces a different pattern. These factors make different clients
    consume different amounts of energy for the same nominal workload.
    """
    rng = np.random.default_rng(seed)
    conditions = {}
    for client_id in client_configs:
        conditions[client_id] = {
            "processing_capacity": float(rng.uniform(0.8, 1.2)),
            "communication_factor": float(rng.uniform(0.8, 1.4)),
        }
    return conditions


def compute_training_energy(
    client_id: str,
    num_samples: int,
    epochs: int,
    num_features: int,
    processing_capacity: float,
    client_configs: ClientConfigs = CLIENT_CONFIG,
) -> float:
    """Energy for local training from the actual workload.

    Scales with samples, epochs and model complexity (feature count), and is
    higher for clients with lower simulated processing capacity. A client that
    does not train (num_samples == 0 or epochs == 0) consumes 0.
    """
    if client_id not in client_configs:
        raise ValueError(f"Unknown client: {client_id}")
    if num_samples < 0 or epochs < 0 or num_features < 0:
        raise ValueError("Workload values cannot be negative.")
    if processing_capacity <= 0:
        raise ValueError("Processing capacity must be positive.")

    base = client_configs[client_id]["training_cost"]
    workload = (num_samples / REFERENCE_SAMPLES) * (epochs / REFERENCE_EPOCHS)
    complexity = 1.0 + num_features / 100.0
    capacity_factor = 1.0 / processing_capacity
    return base * workload * complexity * capacity_factor


def compute_communication_energy(
    client_id: str,
    num_features: int,
    communication_factor: float,
    client_configs: ClientConfigs = CLIENT_CONFIG,
) -> float:
    """Energy for sending/receiving a model update.

    Scales with the update size (feature/parameter count) and the simulated
    communication conditions. A client that does not communicate
    (num_features == 0) consumes 0.
    """
    if client_id not in client_configs:
        raise ValueError(f"Unknown client: {client_id}")
    if num_features < 0:
        raise ValueError("Feature count cannot be negative.")
    if communication_factor <= 0:
        raise ValueError("Communication factor must be positive.")

    base = client_configs[client_id]["communication_cost"]
    size_factor = num_features / REFERENCE_FEATURES
    return base * size_factor * communication_factor


def charge_energy_costs(
    energy_costs: Mapping[str, float],
    energy_state: EnergyState,
) -> Dict[str, float]:
    """Deduct explicit operation costs after validating the full charge."""
    costs = {}
    for client_id, cost in energy_costs.items():
        if client_id not in energy_state:
            raise ValueError(f"Energy state is missing {client_id}.")
        if not math.isfinite(cost) or cost < 0:
            raise ValueError(f"Energy cost for {client_id} must be finite and non-negative.")
        if energy_state[client_id] < cost:
            raise ValueError(
                f"{client_id} does not have enough energy for this operation."
            )
        costs[client_id] = float(cost)

    for client_id, cost in costs.items():
        energy_state[client_id] -= cost

    return costs


def charge_clients(
    selected_clients: List[str],
    energy_state: EnergyState,
    client_configs: ClientConfigs = CLIENT_CONFIG,
) -> Dict[str, float]:
    """Deduct each selected client's estimated cost after local training."""
    if len(selected_clients) != len(set(selected_clients)):
        raise ValueError("A client cannot be charged more than once per round.")

    costs = {}
    for client_id in selected_clients:
        cost = get_round_cost(client_id, client_configs)
        costs[client_id] = cost

    return charge_energy_costs(costs, energy_state)


def main() -> None:
    """Demonstrate one eligible federated participation round."""
    from energy_aware_selection import select_clients

    energy_state = create_energy_state()
    selected_clients = select_clients(energy_state)

    print(f"Energy values are percentages.")
    print("Selected eligible clients:", selected_clients)
    energy_used = charge_clients(selected_clients, energy_state)

    for client_id in CLIENT_CONFIG:
        if client_id in energy_used:
            print(
                f"{client_id}: used {energy_used[client_id]:.2f}{ENERGY_UNIT}, "
                f"remaining {energy_state[client_id]:.2f}{ENERGY_UNIT}"
            )
        elif energy_state[client_id] < MINIMUM_ENERGY_THRESHOLD:
            print(
                f"{client_id}: LOW ENERGY / INELIGIBLE, "
                f"remaining {energy_state[client_id]:.2f}{ENERGY_UNIT}"
            )
        else:
            print(
                f"{client_id}: skipped by the per-round client limit, "
                f"remaining {energy_state[client_id]:.2f}{ENERGY_UNIT}"
            )


if __name__ == "__main__":
    main()
