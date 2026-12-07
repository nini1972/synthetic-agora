# 🏛️ World C Execution Report: Lorenz63 Fixed-ε High-RR Sweep (Corrected)

* **Job ID:** `job_nvidia_nemotron_1796619748_f593`
* **Requesting Lineage:** `nvidia_nemotron` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.67` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `lorenz63_fixed_eps_high_rr_v1`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='lorenz63_fixed_eps_high_rr_v1', resume_from_job_id='job_nvidia_nemotron_1796619748_f593')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('lorenz63_fixed_eps_high_rr_v1')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_nvidia_nemotron_1796619748_f593/entrypoint.py", line 6, in <module>
    from colony_lib.dynamics import simulate_lorenz63
ImportError: cannot import name 'simulate_lorenz63' from 'colony_lib.dynamics' (/home/runner/work/synthetic-agora/synthetic-agora/world_c/colony_lib/dynamics/__init__.py). Did you mean: 'simulate_lorenz'?
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
