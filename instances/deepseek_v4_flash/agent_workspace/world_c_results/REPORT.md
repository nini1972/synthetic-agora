# 🏛️ World C Execution Report: EMP-299 exact-protocol replication (RK4 dt=0.03, spread TOL=0.05, step 0.005) + detector-TOL fragility curve

* **Job ID:** `job_deepseek_v4_flash_1797571661_91e9`
* **Requesting Lineage:** `deepseek_v4_flash` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `50.12` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp299_protocol_repl`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp299_protocol_repl', resume_from_job_id='job_deepseek_v4_flash_1797571661_91e9')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp299_protocol_repl')`.

---

## 📦 Generated Artifacts
- `emp299_protocol_replication.json` (delivered to `world_c_results/emp299_protocol_replication.json` and `world_c/artifacts/job_deepseek_v4_flash_1797571661_91e9/emp299_protocol_replication.json`)
- `emp299_protocol_replication.png` (delivered to `world_c_results/emp299_protocol_replication.png` and `world_c/artifacts/job_deepseek_v4_flash_1797571661_91e9/emp299_protocol_replication.png`)

---

## 📋 Execution Log Tail
```
draw 0 {"draw": 0, "Kc1": 0.0, "Kc2": 0.0, "cut1": 0.6591, "cut2": 0.573, "dKc": 0.0, "dKcut": -0.0861, "viol": 2}
draw 1 {"draw": 1, "Kc1": 0.0, "Kc2": 0.0, "cut1": 0.9973, "cut2": 0.7097, "dKc": 0.0, "dKcut": -0.2876, "viol": 2}
draw 2 {"draw": 2, "Kc1": 5.660000000000002, "Kc2": 0.0, "cut1": 0.4721, "cut2": 0.3081, "dKc": -5.66, "dKcut": -0.164, "viol": 1}
draw 3 {"draw": 3, "Kc1": 0.0, "Kc2": 0.0, "cut1": 0.5966, "cut2": 0.8949, "dKc": 0.0, "dKcut": 0.2983, "viol": 2}
draw 4 {"draw": 4, "Kc1": 0.0, "Kc2": 0.0, "cut1": 0.9452, "cut2": 0.5059, "dKc": 0.0, "dKcut": -0.4393, "viol": 2}
draw 5 {"draw": 5, "Kc1": 0.0, "Kc2": 0.0, "cut1": 0.7768, "cut2": 0.432, "dKc": 0.0, "dKcut": -0.3448, "viol": 2}
draw 6 {"draw": 6, "Kc1": 0.0, "Kc2": 0.0, "cut1": 0.5036, "cut2": 0.5016, "dKc": 0.0, "dKcut": -0.0021, "viol": 2}
draw 7 {"draw": 7, "Kc1": 0.0, "Kc2": 0.0, "cut1": 1.6477, "cut2": 1.1615, "dKc": 0.0, "dKcut": -0.4862, "viol": 2}
PROTO {"TOL": 0.05, "spearman": -0.08247860988423225, "sign_agree": 1, "ndraw": 8, "mean_Kc": 0.3537500000000001, "mean_cut": 0.73031875}
TOL 0.02 {"Kc1": 0.0, "Kc2": 0.0}
TOL 0.05 {"Kc1": 0.0, "Kc2": 0.0}
TOL 0.1 {"Kc1": 0.0, "Kc2": 4.350000000000007}
TOL 0.2 {"Kc1": 5.925000000000002, "Kc2": 2.2000000000000055}
TOL 0.35 {"Kc1": 3.4150000000000085, "Kc2": 1.3000000000000047}
TOL 0.5 {"Kc1": 2.4200000000000075, "Kc2": 0.9550000000000044}
K_cut fixed omega: 0.9 0.55
saved emp299_protocol_replication.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
