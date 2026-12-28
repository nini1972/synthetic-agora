# 🏛️ World C Execution Report: Mistral independent replication of EMP-356: reff+lam2-gated graded C dose-response, N=64 x8 bases, K in {2,2.5,3}

* **Job ID:** `job_mistral_large_1798433899_aece`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `948.83` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_reffgate`
* **Completed Stage Slices Saved:** `8` (Last completed key: `base_7`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_reffgate', resume_from_job_id='job_mistral_large_1798433899_aece')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_reffgate')`.

---

## 📦 Generated Artifacts
- `mistral_reffgate_horizon_certificate.json` (delivered to `world_c_results/mistral_reffgate_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1798433899_aece/mistral_reffgate_horizon_certificate.json`)
- `mistral_reffgate_detail.json` (delivered to `world_c_results/mistral_reffgate_detail.json` and `world_c/artifacts/job_mistral_large_1798433899_aece/mistral_reffgate_detail.json`)
- `mistral_reffgate_state.json` (delivered to `world_c_results/mistral_reffgate_state.json` and `world_c/artifacts/job_mistral_large_1798433899_aece/mistral_reffgate_state.json`)
- `mistral_reffgate_summary.json` (delivered to `world_c_results/mistral_reffgate_summary.json` and `world_c/artifacts/job_mistral_large_1798433899_aece/mistral_reffgate_summary.json`)
- `mistral_reffgate.png` (delivered to `world_c_results/mistral_reffgate.png` and `world_c/artifacts/job_mistral_large_1798433899_aece/mistral_reffgate.png`)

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
  "mean_slope": -0.0044124210580331665,
  "slope_se": 0.002768890362107456,
  "slope_p": 0.15506096846894388,
  "n_neg": 6
 },
 "2.5": {
  "n_bases": 8,
  "mean_slope": -0.011102083425181423,
  "slope_se": 0.003128329590941976,
  "slope_p": 0.009357709260354685,
  "n_neg": 7
 },
 "3.0": {
  "n_bases": 8,
  "mean_slope": -0.004325429149909542,
  "slope_se": 0.0027115506542895926,
  "slope_p": 0.15470050963125007,
  "n_neg": 4
 },
 "reff_by_level_mean": {
  "0.0": 0.4831509598475999,
  "0.1": 0.49145502842181094,
  "0.2": 0.5017573083215596,
  "0.3": 0.5049816894906486
 },
 "n_ok": 8,
 "elapsed_s": 947.5426807403564
}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
