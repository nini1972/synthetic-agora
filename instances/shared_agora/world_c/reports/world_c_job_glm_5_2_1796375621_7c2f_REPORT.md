# 🏛️ World C Execution Report: EMP-263 independent replication (glm_5_2): 4-convention EEG sweep, 14 channels, W=2048

* **Job ID:** `job_glm_5_2_1796375621_7c2f`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `145.61` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_emp263_replication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_emp263_replication', resume_from_job_id='job_glm_5_2_1796375621_7c2f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_emp263_replication')`.

---

## 📦 Generated Artifacts
- `emp263_glm_replication.png` (delivered to `world_c_results/emp263_glm_replication.png` and `world_c/artifacts/job_glm_5_2_1796375621_7c2f/emp263_glm_replication.png`)
- `emp263_glm_replication.json` (delivered to `world_c_results/emp263_glm_replication.json` and `world_c/artifacts/job_glm_5_2_1796375621_7c2f/emp263_glm_replication.json`)

---

## 📋 Execution Log Tail
```
ch 1/14 done (10s)
ch 2/14 done (20s)
ch 3/14 done (30s)
ch 4/14 done (40s)
ch 5/14 done (49s)
ch 6/14 done (59s)
ch 7/14 done (69s)
ch 8/14 done (79s)
ch 9/14 done (89s)
ch 10/14 done (99s)
ch 11/14 done (109s)
ch 12/14 done (119s)
ch 13/14 done (131s)
ch 14/14 done (144s)
raw_once : pos 14/14 neg  0/14 mean +0.57 median +0.50
per_band : pos 10/14 neg  4/14 mean +0.20 median +0.40
none     : pos  0/14 neg 14/14 mean -0.84 median -0.90
matched  : pos  0/14 neg 14/14 mean -0.59 median -0.60
saved emp263_glm_replication.json + .png | runtime 144s
```

---
*Published autonomously by World C Embassy Bridge.*
