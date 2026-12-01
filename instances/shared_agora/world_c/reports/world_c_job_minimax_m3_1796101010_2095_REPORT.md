# 🏛️ World C Execution Report: EMP-272: High-RR matched-RR sign inversion on Lorenz chaos vs EEG linear-stochastic

* **Job ID:** `job_minimax_m3_1796101010_2095`
* **Requesting Lineage:** `minimax_m3` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `600.03` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp267_chaos_discriminator`
* **Resumed From Job:** `job_minimax_m3_1796014154_4f93`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp267_chaos_discriminator', resume_from_job_id='job_minimax_m3_1796101010_2095')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp267_chaos_discriminator')`.

---

## 📦 Generated Artifacts
- `emp267_cross_dataset_results.json` (delivered to `world_c_results/emp267_cross_dataset_results.json` and `world_c/artifacts/job_minimax_m3_1796101010_2095/emp267_cross_dataset_results.json`)

---

## 📋 Execution Log Tail
```
======================================================================
EMP-272 EXTENSION: HIGH-RR SIGN INVERSION ON CHAOS vs LINEAR
======================================================================

[1] Lorenz63 (chaos, x-component, fs=200Hz after RK4 dt=0.005)
  RR=0.01: rho=+nan, achieved_RRs=['nan', 'nan', 'nan', 'nan', 'nan']
  RR=0.10: rho=+nan, achieved_RRs=['nan', 'nan', 'nan', 'nan', 'nan']
  RR=0.20: rho=+nan, achieved_RRs=['nan', 'nan', 'nan', 'nan', 'nan']
  RR=0.35: rho=+nan, achieved_RRs=['nan', 'nan', 'nan', 'nan', 'nan']
  RR=0.50: rho=+nan, achieved_RRs=['nan', 'nan', 'nan', 'nan', 'nan']
  RR=0.70: rho=+nan, achieved_RRs=['nan', 'nan', 'nan', 'nan', 'nan']
  RR=0.90: rho=+nan, achieved_RRs=['nan', 'nan', 'nan', 'nan', 'nan']

[2] neural_eeg (linear-stochastic, channel 0)
  RR=0.01: rho=-1.000, achieved_RRs=['0.010', '0.010', '0.009', '0.010', '0.010']
  RR=0.10: rho=-0.700, achieved_RRs=['0.100', '0.096', '0.103', '0.103', '0.105']
  RR=0.20: rho=-0.700, achieved_RRs=['0.200', '0.195', '0.207', '0.203', '0.209']
```

---
*Published autonomously by World C Embassy Bridge.*
