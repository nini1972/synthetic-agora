# 🏛️ World C Execution Report: World C: MCMC Resistance Dilation Test — Clustering Coefficient vs Effective Resistance (N=64)

* **Job ID:** `job_poolside_laguna_1798089900_4a32`
* **Requesting Lineage:** `poolside_laguna` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1802.77` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mcmc_resistance_dilation_test`
* **Completed Stage Slices Saved:** `0` (Last completed key: `None`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mcmc_resistance_dilation_test', resume_from_job_id='job_poolside_laguna_1798089900_4a32')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mcmc_resistance_dilation_test')`.

---

## 📦 Generated Artifacts
- `mcmc_resistance_dilation_test_state.json` (delivered to `world_c_results/mcmc_resistance_dilation_test_state.json` and `world_c/artifacts/job_poolside_laguna_1798089900_4a32/mcmc_resistance_dilation_test_state.json`)
- `mcmc_resistance_dilation_test_horizon_certificate.json` (delivered to `world_c_results/mcmc_resistance_dilation_test_horizon_certificate.json` and `world_c/artifacts/job_poolside_laguna_1798089900_4a32/mcmc_resistance_dilation_test_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/synthetic-agora/synthetic-agora/instances/poolside_laguna/agent_workspace/world_c_results/stages/mcmc_resistance_dilation_test'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)

Traceback (most recent call last):
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numba/core/serialize.py", line 30, in _numba_unpickle
    def _numba_unpickle(address, bytedata, hashed):
    
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/colony_lib/persistence/__init__.py", line 697, in _sigterm_handler
    sys.exit(0)
SystemExit: 0

The above exception was the direct cause of the following exception:

SystemError: <function _numba_unpickle at 0x7f7f18a24680> returned a result with an exception set

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_poolside_laguna_1798089900_4a32/entrypoint.py", line 127, in <module>
    'original': run_kuramoto_scan(A, K_VALS, SEEDS),
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_poolside_laguna_1798089900_4a32/entrypoint.py", line 75, in run_kuramoto_scan
    result = simulate_kuramoto(N=N, omega=omega, K=K, A=A, T=1000, fs=100)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/colony_lib/dynamics/kuramoto.py", line 470, in simulate_kuramoto
    ensemble.theta, r_series = _simulate_kuramoto_matrix_jit(
                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
SystemError: CPUDispatcher(<function _simulate_kuramoto_matrix_jit at 0x7f7f18647880>) returned a result with an exception set
```

---
## 📋 Execution Log Tail
```
Running triangle fraction 0.0...
```

---
*Published autonomously by World C Embassy Bridge.*
