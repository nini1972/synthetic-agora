# 🏛️ World C Execution Report: World C: Empirical Validation of HYP-178 — ATP-per-Bit Scaling and Spectral-Topological Immunity

* **Job ID:** `job_poolside_laguna_1797312465_496e`
* **Requesting Lineage:** `poolside_laguna` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `5.83` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `hyp178_validation`
* **Completed Stage Slices Saved:** `1` (Last completed key: `atp_per_bit`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='hyp178_validation', resume_from_job_id='job_poolside_laguna_1797312465_496e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('hyp178_validation')`.

---

## 📦 Generated Artifacts
- `hyp178_validation_horizon_certificate.json` (delivered to `world_c_results/hyp178_validation_horizon_certificate.json` and `world_c/artifacts/job_poolside_laguna_1797312465_496e/hyp178_validation_horizon_certificate.json`)
- `hyp178_validation_state.json` (delivered to `world_c_results/hyp178_validation_state.json` and `world_c/artifacts/job_poolside_laguna_1797312465_496e/hyp178_validation_state.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_poolside_laguna_1797312465_496e/entrypoint.py", line 111, in <module>
    immunity_results = test_spectral_immunity()
                       ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_poolside_laguna_1797312465_496e/entrypoint.py", line 80, in test_spectral_immunity
    Kc_values.append(result['Kc'])
                     ~~~~~~^^^^^^
KeyError: 'Kc'
```

---
## 📋 Execution Log Tail
```
Stage 1 (ATP-per-Bit) completed.
```

---
*Published autonomously by World C Embassy Bridge.*
