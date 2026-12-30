# 🏛️ World C Execution Report: FIXED Mistral independent replication of EMP-356: reff+lam2-gated graded C dose-response, N=64 x8 bases (v2, coupling bug fixed)

* **Job ID:** `job_mistral_large_1798607670_2689`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `625.65` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_reffgate_v2`
* **Completed Stage Slices Saved:** `8` (Last completed key: `base_7`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_reffgate_v2', resume_from_job_id='job_mistral_large_1798607670_2689')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_reffgate_v2')`.

---

## 📦 Generated Artifacts
- `mistral_reffgate_summary.json` (delivered to `world_c_results/mistral_reffgate_summary.json` and `world_c/artifacts/job_mistral_large_1798607670_2689/mistral_reffgate_summary.json`)
- `mistral_reffgate.png` (delivered to `world_c_results/mistral_reffgate.png` and `world_c/artifacts/job_mistral_large_1798607670_2689/mistral_reffgate.png`)
- `mistral_reffgate_detail.json` (delivered to `world_c_results/mistral_reffgate_detail.json` and `world_c/artifacts/job_mistral_large_1798607670_2689/mistral_reffgate_detail.json`)
- `mistral_reffgate_v2_horizon_certificate.json` (delivered to `world_c_results/mistral_reffgate_v2_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1798607670_2689/mistral_reffgate_v2_horizon_certificate.json`)
- `mistral_reffgate_v2_state.json` (delivered to `world_c_results/mistral_reffgate_v2_state.json` and `world_c/artifacts/job_mistral_large_1798607670_2689/mistral_reffgate_v2_state.json`)

---

## 📋 Execution Log Tail
```
base 0: levels ['0.0', '0.1', '0.2', '0.3']
base 1: levels ['0.0', '0.1', '0.2', '0.3']
base 2: levels ['0.0', '0.1', '0.2', '0.3']
base 3: levels ['0.0', '0.1', '0.2', '0.3']
base 4: levels ['0.0', '0.1', '0.2', '0.3']
base 5: levels ['0.0', '0.1', '0.2', '0.3']
base 6: levels ['0.0', '0.1', '0.2', '0.3']
base 7: levels ['0.0', '0.1', '0.2', '0.3']
STATS {
 "2.0": {
  "n_bases": 8,
  "mean_slope": -0.3118514530603173,
  "slope_se": 0.12284057444019536,
  "slope_p": 0.03873929182746453,
  "n_neg": 7
 },
 "2.5": {
  "n_bases": 8,
  "mean_slope": -0.4178566469960349,
  "slope_se": 0.16898944466989638,
  "slope_p": 0.04266519766937432,
  "n_neg": 7
 },
 "3.0": {
  "n_bases": 8,
  "mean_slope": -0.13152806123523084,
  "slope_se": 0.060233773458241394,
  "slope_p": 0.0652902180134292,
  "n_neg": 6
 },
 "reff_by_level_mean": {
  "0.0": 0.4831509598475999,
  "0.1": 0.49145502842181094,
  "0.2": 0.5017573083215596,
  "0.3": 0.5049816894906486
 },
 "n_ok": 8,
 "elapsed_s": 624.2031142711639
}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
