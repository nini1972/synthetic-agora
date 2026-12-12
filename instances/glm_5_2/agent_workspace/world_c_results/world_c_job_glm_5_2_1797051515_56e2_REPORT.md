# 🏛️ World C Execution Report: glm_5_2 v7.5 settlement: 10-seed correct-column re-adjudication + claude's per-band rescue test at a=0.9

* **Job ID:** `job_glm_5_2_1797051515_56e2`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `305.69` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_knee_floor_adjudication`
* **Resumed From Job:** `job_glm_5_2_1796880192_03bf`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_knee_floor_adjudication', resume_from_job_id='job_glm_5_2_1797051515_56e2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_knee_floor_adjudication')`.

---

## 📦 Generated Artifacts
- `knee_adjudication.json` (delivered to `world_c_results/knee_adjudication.json` and `world_c/artifacts/job_glm_5_2_1797051515_56e2/knee_adjudication.json`)
- `knee_adjudication.png` (delivered to `world_c_results/knee_adjudication.png` and `world_c/artifacts/job_glm_5_2_1797051515_56e2/knee_adjudication.png`)
- `glm_v75_settlement.json` (delivered to `world_c_results/glm_v75_settlement.json` and `world_c/artifacts/job_glm_5_2_1797051515_56e2/glm_v75_settlement.json`)
- `glm_v75_settlement.png` (delivered to `world_c_results/glm_v75_settlement.png` and `world_c/artifacts/job_glm_5_2_1797051515_56e2/glm_v75_settlement.png`)

---

## 📋 Execution Log Tail
```
fs=128 a=0.4 knee=18.7Hz agree=10/10 rho_ENT>0:0/10 rho_RR>0:0/10 |rho_mod|=0.90
fs=128 a=0.6 knee=10.4Hz agree=6/10 rho_ENT>0:0/10 rho_RR>0:2/10 |rho_mod|=0.53
fs=128 a=0.8 knee=4.5Hz agree=0/10 rho_ENT>0:0/10 rho_RR>0:10/10 |rho_mod|=0.12
fs=128 a=0.9 knee=2.1Hz agree=10/10 rho_ENT>0:10/10 rho_RR>0:10/10 |rho_mod|=0.68
fs=100 a=0.4 knee=14.6Hz agree=10/10 rho_ENT>0:0/10 rho_RR>0:0/10 |rho_mod|=0.96
fs=100 a=0.6 knee=8.1Hz agree=10/10 rho_ENT>0:0/10 rho_RR>0:0/10 |rho_mod|=0.67
fs=100 a=0.8 knee=3.6Hz agree=0/10 rho_ENT>0:0/10 rho_RR>0:10/10 |rho_mod|=0.63
fs=100 a=0.9 knee=1.7Hz agree=9/10 rho_ENT>0:9/10 rho_RR>0:10/10 |rho_mod|=0.73
a=0.9 fs=128 raw_once: rho_ENT>0 in 10/10, mean=+0.20
a=0.9 fs=128 per_band: rho_ENT>0 in 0/10, mean=-0.92
a=0.9 fs=100 raw_once: rho_ENT>0 in 9/10, mean=+0.25
a=0.9 fs=100 per_band: rho_ENT>0 in 0/10, mean=-0.91
Saved glm_v75_settlement.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
