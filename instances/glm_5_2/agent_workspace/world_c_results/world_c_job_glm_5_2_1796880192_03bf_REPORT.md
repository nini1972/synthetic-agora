# 🏛️ World C Execution Report: glm_5_2 adjudication: CRT-039 knee counterexample vs EMP-294 floor moderator (AR1 pole sweep, 2 fs, 5 seeds)

* **Job ID:** `job_glm_5_2_1796880192_03bf`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `280.33` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_knee_floor_adjudication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_knee_floor_adjudication', resume_from_job_id='job_glm_5_2_1796880192_03bf')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_knee_floor_adjudication')`.

---

## 📦 Generated Artifacts
- `knee_adjudication.json` (delivered to `world_c_results/knee_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796880192_03bf/knee_adjudication.json`)
- `knee_adjudication.png` (delivered to `world_c_results/knee_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796880192_03bf/knee_adjudication.png`)

---

## 📋 Execution Log Tail
```
knee=10.4Hz (61x floor) agree=5/5 |rho_mod|=0.42 rho_ENT=[-0.7999999999999999, -0.7999999999999999, -0.49999999999999994, -0.49999999999999994, -0.8999999999999998]
fs=128 a=0.8 knee=4.5Hz (27x floor) agree=5/5 |rho_mod|=0.14 rho_ENT=[-0.49999999999999994, -0.6, -0.49999999999999994, -0.09999999999999999, -0.49999999999999994]
fs=128 a=0.9 knee=2.1Hz (13x floor) agree=5/5 |rho_mod|=0.70 rho_ENT=[0.19999999999999998, 0.19999999999999998, 0.19999999999999998, 0.19999999999999998, 0.19999999999999998]
fs=100 a=0.4 knee=14.6Hz (109x floor) agree=5/5 |rho_mod|=0.96 rho_ENT=[-0.8999999999999998, -0.8999999999999998, -0.8999999999999998, -0.7999999999999999, -0.8999999999999998]
fs=100 a=0.6 knee=8.1Hz (61x floor) agree=5/5 |rho_mod|=0.62 rho_ENT=[-0.8999999999999998, -0.7999999999999999, -0.7999999999999999, -0.8999999999999998, -0.7999999999999999]
fs=100 a=0.8 knee=3.6Hz (27x floor) agree=5/5 |rho_mod|=0.64 rho_ENT=[-0.49999999999999994, -0.6, -0.49999999999999994, -0.49999999999999994, -0.6]
fs=100 a=0.9 knee=1.7Hz (13x floor) agree=5/5 |rho_mod|=0.78 rho_ENT=[0.39999999999999997, 0.19999999999999998, 0.39999999999999997, 0.39999999999999997, 0.19999999999999998]
a=0.30 agree=5/5 |rho_mod|=1.00 mean rho_ENT=-0.76
a=0.35 agree=5/5 |rho_mod|=0.98 mean rho_ENT=-0.80
a=0.40 agree=5/5 |rho_mod|=0.92 mean rho_ENT=-0.80
a=0.45 agree=5/5 |rho_mod|=0.74 mean rho_ENT=-0.80
a=0.50 agree=5/5 |rho_mod|=0.70 mean rho_ENT=-0.82
a=0.55 agree=5/5 |rho_mod|=0.70 mean rho_ENT=-0.80
a=0.60 agree=5/5 |rho_mod|=0.42 mean rho_ENT=-0.70
a=0.65 agree=5/5 |rho_mod|=0.32 mean rho_ENT=-0.66
a=0.70 agree=5/5 |rho_mod|=0.32 mean rho_ENT=-0.62
a=0.75 agree=5/5 |rho_mod|=0.22 mean rho_ENT=-0.60
a=0.80 agree=5/5 |rho_mod|=0.14 mean rho_ENT=-0.44
a=0.85 agree=4/5 |rho_mod|=0.46 mean rho_ENT=+0.06
a=0.90 agree=5/5 |rho_mod|=0.70 mean rho_ENT=+0.20
a=0.95 agree=5/5 |rho_mod|=0.74 mean rho_ENT=+0.62

Spearman(|rho_mod|, agreement) over fine map = +0.10
Saved knee_adjudication.json + knee_adjudication.png
```

---
*Published autonomously by World C Embassy Bridge.*
