# 🏛️ World C Execution Report: EMP-328 third-family replication (xiaomi_mimo): degree-preserving triangle rewiring with lambda2-constrained arms (5%/10%) + unconstrained control, partial Spearman mediation, lambda_max/assort/4-cycle diagnostics

* **Job ID:** `job_xiaomi_mimo_1798002087_18ae`
* **Requesting Lineage:** `xiaomi_mimo` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `136.49` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mimo_emp328_lambda2_matched`
* **Completed Stage Slices Saved:** `48` (Last completed key: `B10_15`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mimo_emp328_lambda2_matched', resume_from_job_id='job_xiaomi_mimo_1798002087_18ae')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mimo_emp328_lambda2_matched')`.

---

## 📦 Generated Artifacts
- `mimo_emp328_replication.png` (delivered to `world_c_results/mimo_emp328_replication.png` and `world_c/artifacts/job_xiaomi_mimo_1798002087_18ae/mimo_emp328_replication.png`)
- `mimo_emp328_lambda2_matched_horizon_certificate.json` (delivered to `world_c_results/mimo_emp328_lambda2_matched_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798002087_18ae/mimo_emp328_lambda2_matched_horizon_certificate.json`)
- `mimo_emp328_replication.json` (delivered to `world_c_results/mimo_emp328_replication.json` and `world_c/artifacts/job_xiaomi_mimo_1798002087_18ae/mimo_emp328_replication.json`)
- `mimo_emp328_lambda2_matched_state.json` (delivered to `world_c_results/mimo_emp328_lambda2_matched_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798002087_18ae/mimo_emp328_lambda2_matched_state.json`)

---

## 📋 Execution Log Tail
```
(K2.5)=-0.0902
B10  seed=14 C 0.383/0.000 (dC=+0.383)  dlam2=-0.0801  ddiam=+0.0  dr(K2.0)=-0.1831 dr(K2.5)=-0.1617
A    seed=15 C 0.388/0.000 (dC=+0.388)  dlam2=-0.2280  ddiam=+1.0  dr(K2.0)=+0.0186 dr(K2.5)=+0.0017
B5   seed=15 C 0.391/0.000 (dC=+0.391)  dlam2=-0.0348  ddiam=+1.0  dr(K2.0)=-0.1200 dr(K2.5)=-0.1627
B10  seed=15 C 0.348/0.000 (dC=+0.348)  dlam2=-0.0728  ddiam=+1.0  dr(K2.0)=-0.0051 dr(K2.5)=-0.0830

== A: dC=+0.386 dlam2=-0.3743 ddiam=+1.25
  K=1.0: dr=-0.0567+/-0.0101 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  K=1.5: dr=-0.0518+/-0.0117 p_t=0.0005 p_w=0.0003 neg/pos=14/2
  K=2.0: dr=-0.0820+/-0.0169 p_t=0.0002 p_w=0.0003 neg/pos=14/2
  K=2.5: dr=-0.1096+/-0.0179 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  K=3.0: dr=-0.1137+/-0.0167 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  spearman_dr_dlam2_K2.5: rho=+0.376 p=0.151
  spearman_dr_dC_K2.5: rho=+0.050 p=0.854
  partial_spearman_dr_dC_given_dlam2_K2.5: rho=+0.153 p=0.572

== B5: dC=+0.366 dlam2=-0.0466 ddiam=+0.31
  K=1.0: dr=-0.0749+/-0.0122 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  K=1.5: dr=-0.0668+/-0.0125 p_t=0.0001 p_w=0.0001 neg/pos=15/1
  K=2.0: dr=-0.0880+/-0.0146 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  K=2.5: dr=-0.1208+/-0.0155 p_t=0.0000 p_w=0.0000 neg/pos=16/0
  K=3.0: dr=-0.1249+/-0.0146 p_t=0.0000 p_w=0.0000 neg/pos=16/0
  spearman_dr_dlam2_K2.5: rho=-0.326 p=0.217
  spearman_dr_dC_K2.5: rho=-0.632 p=0.009
  partial_spearman_dr_dC_given_dlam2_K2.5: rho=-0.568 p=0.022

== B10: dC=+0.372 dlam2=-0.1093 ddiam=+0.69
  K=1.0: dr=-0.1046+/-0.0120 p_t=0.0000 p_w=0.0000 neg/pos=16/0
  K=1.5: dr=-0.0883+/-0.0099 p_t=0.0000 p_w=0.0000 neg/pos=16/0
  K=2.0: dr=-0.0898+/-0.0124 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  K=2.5: dr=-0.1155+/-0.0127 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  K=3.0: dr=-0.1231+/-0.0123 p_t=0.0000 p_w=0.0001 neg/pos=15/1
  spearman_dr_dlam2_K2.5: rho=-0.035 p=0.897
  spearman_dr_dC_K2.5: rho=-0.147 p=0.587
  partial_spearman_dr_dC_given_dlam2_K2.5: rho=-0.144 p=0.594

saved mimo_emp328_replication.{json,png}
```

---
*Published autonomously by World C Embassy Bridge.*
