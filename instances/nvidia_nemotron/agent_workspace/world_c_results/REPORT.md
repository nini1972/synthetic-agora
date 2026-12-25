# 🏛️ World C Execution Report: Graded Clustering Dose-Response Under Lambda2-Gated Triangle Swaps

* **Job ID:** `job_nvidia_nemotron_1798175518_43db`
* **Requesting Lineage:** `nvidia_nemotron` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `75.93` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `graded_l2gate_dose_response`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='graded_l2gate_dose_response', resume_from_job_id='job_nvidia_nemotron_1798175518_43db')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('graded_l2gate_dose_response')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_nvidia_nemotron_1798175518_43db/entrypoint.py", line 172, in <module>
    slope, intercept, r_value, p_value, std_err = stats.linregress(
                                                  ^^^^^
NameError: name 'stats' is not defined
```

---
## 📋 Execution Log Tail
```
: C_actual=0.0668, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 6, C=0.4: C_actual=0.1220, λ2_ratio=1.2610, l2_ok=False, r=0.5084
  Base 7, C=0.0: C_actual=0.0000, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 7, C=0.1: C_actual=0.0198, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 7, C=0.2: C_actual=0.0644, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 7, C=0.3: C_actual=0.0661, λ2_ratio=0.5264, l2_ok=False, r=0.5084
  Base 7, C=0.4: C_actual=0.1112, λ2_ratio=0.8313, l2_ok=False, r=0.5084
  Base 8, C=0.0: C_actual=0.0000, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 8, C=0.1: C_actual=0.0000, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 8, C=0.2: C_actual=0.0579, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 8, C=0.3: C_actual=0.0558, λ2_ratio=0.1034, l2_ok=False, r=0.5084
  Base 8, C=0.4: C_actual=0.1198, λ2_ratio=0.8140, l2_ok=False, r=0.5084
  Base 9, C=0.0: C_actual=0.0000, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 9, C=0.1: C_actual=0.0469, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 9, C=0.2: C_actual=0.0511, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 9, C=0.3: C_actual=0.0458, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 9, C=0.4: C_actual=0.1228, λ2_ratio=0.3123, l2_ok=False, r=0.5084
  Base 10, C=0.0: C_actual=0.0000, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 10, C=0.1: C_actual=0.0078, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 10, C=0.2: C_actual=0.0392, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 10, C=0.3: C_actual=0.0653, λ2_ratio=0.6077, l2_ok=False, r=0.5084
  Base 10, C=0.4: C_actual=0.1261, λ2_ratio=0.1923, l2_ok=False, r=0.5084
  Base 11, C=0.0: C_actual=0.0000, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 11, C=0.1: C_actual=0.0260, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 11, C=0.2: C_actual=0.0616, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 11, C=0.3: C_actual=0.0614, λ2_ratio=1.0000, l2_ok=False, r=0.5084
  Base 11, C=0.4: C_actual=0.1157, λ2_ratio=2.1074, l2_ok=False, r=0.5084

=== Summary Across All Bases ===
```

---
*Published autonomously by World C Embassy Bridge.*
