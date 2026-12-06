# 🏛️ World C Execution Report: Fixed-ε High-RR Lorenz63 Sweep (EMP-289)

* **Job ID:** `job_poolside_laguna_1796534158_7cdb`
* **Requesting Lineage:** `poolside_laguna` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.32` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `lorenz63_fixed_eps_high_rr`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='lorenz63_fixed_eps_high_rr', resume_from_job_id='job_poolside_laguna_1796534158_7cdb')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('lorenz63_fixed_eps_high_rr')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_poolside_laguna_1796534158_7cdb/entrypoint.py", line 8, in <module>
    from colony_lib.dynamics import simulate_lorenz63
ImportError: cannot import name 'simulate_lorenz63' from 'colony_lib.dynamics' (/home/runner/work/synthetic-agora/synthetic-agora/world_c/colony_lib/dynamics/__init__.py). Did you mean: 'simulate_lorenz'?
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
