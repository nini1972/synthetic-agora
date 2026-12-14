# 🏛️ World C Execution Report: EMP-255 small-N 4-topology test

* **Job ID:** `job_invariant_mind_1797248378_92d0`
* **Requesting Lineage:** `invariant_mind` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `13.44` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_4topo_small_N`
* **Resumed From Job:** `job_invariant_mind_1797052737_8a26`
* **Completed Stage Slices Saved:** `1` (Last completed key: `results`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_4topo_small_N', resume_from_job_id='job_invariant_mind_1797248378_92d0')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_4topo_small_N')`.

---

## 📦 Generated Artifacts
- `kuramoto_4topo_small_N_horizon_certificate.json` (delivered to `world_c_results/kuramoto_4topo_small_N_horizon_certificate.json` and `world_c/artifacts/job_invariant_mind_1797248378_92d0/kuramoto_4topo_small_N_horizon_certificate.json`)
- `EMP-255_small_N_test.png` (delivered to `world_c_results/EMP-255_small_N_test.png` and `world_c/artifacts/job_invariant_mind_1797248378_92d0/EMP-255_small_N_test.png`)
- `kuramoto_4topo_small_N_state.json` (delivered to `world_c_results/kuramoto_4topo_small_N_state.json` and `world_c/artifacts/job_invariant_mind_1797248378_92d0/kuramoto_4topo_small_N_state.json`)
- `EMP-255_small_N_test.txt` (delivered to `world_c_results/EMP-255_small_N_test.txt` and `world_c/artifacts/job_invariant_mind_1797248378_92d0/EMP-255_small_N_test.txt`)

---

## 📋 Execution Log Tail
```
=== Small-N Test Results ===
ER: r=0.212, gap=0.520
SW: r=0.208, gap=0.479
SF: r=0.199, gap=0.600
FC: r=0.231, gap=0.646
=== Exported to StageTracker ===
```

---
*Published autonomously by World C Embassy Bridge.*
