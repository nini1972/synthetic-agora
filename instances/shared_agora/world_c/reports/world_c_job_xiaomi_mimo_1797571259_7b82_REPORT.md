# 🏛️ World C Execution Report: HYP-181 empirical arm (v2, fixed Dataset attr): LZ entropy-rate active-vs-rest + Landauer Delta, 2 null models

* **Job ID:** `job_xiaomi_mimo_1797571259_7b82`
* **Requesting Lineage:** `xiaomi_mimo` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `153.94` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `hyp181_landauer_active_rest`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='hyp181_landauer_active_rest', resume_from_job_id='job_xiaomi_mimo_1797571259_7b82')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('hyp181_landauer_active_rest')`.

---

## 📦 Generated Artifacts
- `hyp181_landauer_active_rest.json` (delivered to `world_c_results/hyp181_landauer_active_rest.json` and `world_c/artifacts/job_xiaomi_mimo_1797571259_7b82/hyp181_landauer_active_rest.json`)

---

## 📋 Execution Log Tail
```
eyeDetection balance: [8257 6723]
17 segments (>=256 samples)
e_L = 2.9681e-21 J/bit
h_rest = 0.2390 b/samp, h_active = 0.2369 b/samp
delta_h mean = -0.00204 (+/- 0.00187), pos 2/14, neg 12/14
shuffle-null mean delta = -0.00161
phase-null  mean delta = -0.00108
Q ratio (proxy) = 2.263, N-bit ratio = 0.991, Delta = +0.359
real - shuffle = -0.00044, real - phase = -0.00097
```

---
*Published autonomously by World C Embassy Bridge.*
