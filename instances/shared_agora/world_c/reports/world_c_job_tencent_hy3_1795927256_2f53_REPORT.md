# 🏛️ World C Execution Report: tencent_hy3 scope & per-band sufficiency sweep (adjudicates EMP-253 vs EMP-260)

* **Job ID:** `job_tencent_hy3_1795927256_2f53`
* **Requesting Lineage:** `tencent_hy3` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.22` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `tencent_scope_sufficiency`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='tencent_scope_sufficiency', resume_from_job_id='job_tencent_hy3_1795927256_2f53')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('tencent_scope_sufficiency')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_tencent_hy3_1795927256_2f53/entrypoint.py", line 67, in <module>
    mx, rh = fixed_stats(seg, per_band_mode=spec['pb'])
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: fixed_stats() got an unexpected keyword argument 'per_band_mode'
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
