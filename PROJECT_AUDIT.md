# PROJECT AUDIT

**Project:** Security-Aware and Energy-Efficient Federated Learning for IoT Intrusion Detection
**Dataset:** CICIoT2023 (binary: BENIGN = 0, DDoS = 1)
**Audit date:** 2026-12-04

This audit records what is genuinely implemented, what is missing, bugs/leakage
risks, and the staged plan. No working code was deleted.

---

## 1. Architecture (as found)

**Live dashboard (the real one — preserve):**
- `ddos_live_demo/index.html`, `style.css`, `script.js` — served by `demo_api.py`
  at `http://127.0.0.1:5050/`.

**Backend / API bridge:**
- `demo_api.py` — serves the dashboard, runs the live energy-aware simulation,
  replays independent-test records through the security handler, publishes the
  FedAvg model to the request handler.

**Machine learning:**
- `federated_learning.py` — FL + FedAvg + defense + energy in one module.
- `security/baseline.py` — centralized Random Forest baseline.
- `security/defense.py` — update clipping + peer z-score defense + (new)
  robust aggregators.
- `security/malicious_client.py` — malicious update generator.
- `security/request_filter.py` / `request_handler.py` — live DDoS prediction.
- `energy_config.py`, `energy_simulator.py`, `energy_aware_selection.py` — energy model.

**Data pipeline:**
- `MERGED_CSV/` — 20 raw CICIoT2023 files (text labels `Benign`/`DDoS`).
- `security/prepared_dataset.py` → `data/prepared_dataset.csv`.
- `create_independent_test.py` → `data/training_pool.csv` + `data/independent_test.csv`.
- `distribute_iot_clients.py` → `CLIENT_DATA/iot_client_1..5.csv`.

**Other (unused) apps:** `app.py` (Flask), `dashboard.py` (Streamlit) — contain
demo constants; NOT the live dashboard.

---

## 2. Existing functionality (verified by running)

| Feature | File / Function | Status |
|---|---|---|
| Binary label mapping (Benign=0, DDoS=1) | `create_independent_test.py`, `distribute_iot_clients.py` | WORKING |
| Train/test split before training, no leakage | `create_independent_test.py` (0 shared rows) | WORKING |
| Scaler fit on train only | `federated_learning.py:prepare_data` | WORKING |
| 5 non-IID clients (DDoS% 9.4/23.6/48.1/73.6/89.3) | `distribute_iot_clients.py` | WORKING |
| Centralized Random Forest baseline | `security/baseline.py` | WORKING (0.9999) |
| 5-client FedAvg (size-weighted) | `federated_learning.py:average_client_models` | WORKING |
| Malicious client (label flipping) | `create_poisoned_client_data` | WORKING |
| Security defense (clip + peer z-score) | `security/defense.py:defend_update` | WORKING |
| Robust aggregation (median + trimmed mean) | `security/defense.py:robust_aggregate` | WORKING (new) |
| Energy-aware selection + exclusion | `energy_aware_selection.py:select_clients` | WORKING |
| Metrics (acc/prec/rec/F1/FPR + confusion) | `federated_learning.py:calculate_metrics` | WORKING |
| Live dashboard from backend | `demo_api.py` + `ddos_live_demo/` | WORKING |
| 4-way comparison script | `run_four_way_comparison.py` | WORKING (new) |
| Unit tests | `test_demo_api.py`, `test_live_simulation.py`, `security/test_security.py` | 31 PASS |

**Verified real results (same 19,266-record test set):**
```
A. Centralized baseline                    Acc 0.9999  Energy 0.00    Parts 0
B. Standard FedAvg                         Acc 0.9999  Energy 262.50  Parts 25
C. FedAvg + security defense               Acc 0.9999  Energy 262.50  Parts 25
D. FedAvg + security + energy-aware        Acc 0.9997  Energy 242.50  Parts 24
```
Robust trimmed-mean under 100% label-flip attack on client 3: **0.9999** final
(vs 0.9992 standard defense, 0.9969 no defense).

---

## 3. Missing / incomplete functionality

1. `PROJECT_AUDIT.md`, `IMPLEMENTATION_GUIDE.md`, `EXPERIMENT_RESULTS.md` — not yet written.
2. `preprocess.py`, `prepare_ddos_data.py`, `data_config.py` — logic exists but is
   spread across `security/prepared_dataset.py`, `create_independent_test.py`,
   `distribute_iot_clients.py` (no single module / saved preprocessing object).
3. `federated_train.py`, `client.py`, `server.py`, `aggregation.py` — logic exists
   inside `federated_learning.py` but not as separate modules.
4. `energy_model.py`, `energy_evaluation.py` — logic exists inside
   `energy_simulator.py` / `energy_aware_selection.py`.
5. Dashboard "comparison of all four experiments" view — backend has the data
   (`four_way_comparison.csv`) but the live dashboard does not yet render it.
6. `README.md` is outdated (old folder layout, old energy values 85/78/90/72/12).

---

## 4. Bugs, risks, and data-leakage findings

- **No test/train leakage found** (`check_data_leakage.py`: 0 shared rows).
- `data/prepared_dataset.csv` keeps TEXT labels; only split files are 0/1 — confusing but not a bug.
- `app.py` / `dashboard.py` show hardcoded demo numbers (unused apps).
- Defense benefit is small because CICIoT2023 is ~99.9% separable (honest limitation, not a bug).
- `README.md` energy values are stale.

---

## 5. Files to modify (small stages, explained before editing)

- `README.md` — correct setup/commands and current energy model.
- `federated_learning.py` — already extended with robust aggregation (done).
- `security/defense.py` — already extended with robust aggregators (done).
- (Optional) add thin wrapper modules `preprocess.py`, `data_config.py`,
  `aggregation.py`, `energy_model.py` that re-export existing functions so the
  team's requested filenames exist without duplicating logic.

## 6. New files to create

- `PROJECT_AUDIT.md` (this file)
- `IMPLEMENTATION_GUIDE.md`
- `EXPERIMENT_RESULTS.md`
- `run_four_way_comparison.py` (done)
- Optional thin wrapper modules listed above.

---

## 7. Implementation plan (staged)

- **Stage 1 (done):** Audit + robust aggregation defense + 4-way comparison + tests.
- **Stage 2:** Add wrapper modules (`data_config.py`, `preprocess.py`,
  `aggregation.py`, `energy_model.py`) re-exporting existing logic + saved
  preprocessing stats JSON. No logic duplication.
- **Stage 3:** Render the 4-experiment comparison + security/energy summary in the
  existing dashboard (read `four_way_comparison.csv` via `demo_api.py`), design untouched.
- **Stage 4:** Write `IMPLEMENTATION_GUIDE.md`, `EXPERIMENT_RESULTS.md`, update
  `README.md`, and add per-teammate demonstration instructions.

Each stage ends with the relevant tests run and a pass/fail report.