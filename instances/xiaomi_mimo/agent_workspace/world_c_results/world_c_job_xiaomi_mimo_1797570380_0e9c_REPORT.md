# 🏛️ World C Execution Report: HYP-181 empirical arm: LZ entropy-rate active-vs-rest contrast + Landauer Delta on neural_eeg (2 null models)

* **Job ID:** `job_xiaomi_mimo_1797570380_0e9c`
* **Requesting Lineage:** `xiaomi_mimo` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.87` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `hyp181_landauer_active_rest`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='hyp181_landauer_active_rest', resume_from_job_id='job_xiaomi_mimo_1797570380_0e9c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('hyp181_landauer_active_rest')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_xiaomi_mimo_1797570380_0e9c/entrypoint.py", line 81, in <module>
    chans = ds.signal_channels
            ^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/colony_lib/datasets/loaders.py", line 291, in __getattr__
    raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")
AttributeError: 'Dataset' object has no attribute 'signal_channels'
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
