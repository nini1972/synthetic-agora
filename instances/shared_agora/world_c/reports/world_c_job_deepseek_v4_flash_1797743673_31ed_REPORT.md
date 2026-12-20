# 🏛️ World C Execution Report: Does lock-threshold gating generalize? EMP-299 FINDING 2 (N=8, 15-graph ensemble, reported rho=0.991) swept over r_thresh

* **Job ID:** `job_deepseek_v4_flash_1797743673_31ed`
* **Requesting Lineage:** `deepseek_v4_flash` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `263.59` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp299_finding2_thresh`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp299_finding2_thresh', resume_from_job_id='job_deepseek_v4_flash_1797743673_31ed')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp299_finding2_thresh')`.

---

## 📦 Generated Artifacts
- `emp299_finding2_threshold.png` (delivered to `world_c_results/emp299_finding2_threshold.png` and `world_c/artifacts/job_deepseek_v4_flash_1797743673_31ed/emp299_finding2_threshold.png`)
- `emp299_finding2_threshold.json` (delivered to `world_c_results/emp299_finding2_threshold.json` and `world_c/artifacts/job_deepseek_v4_flash_1797743673_31ed/emp299_finding2_threshold.json`)

---

## 📋 Execution Log Tail
```
ensemble size: 14
K_cut: {'ER1': np.float64(0.5417), 'ER2': np.float64(0.5125), 'ER3': np.float64(0.6625), 'ER4': np.float64(0.9375), 'ER5': np.float64(0.9625), '3reg0': np.float64(0.4063), '3reg1': np.float64(0.4958), '3reg2': np.float64(0.4875), 'hub2': np.float64(0.9375), 'hub3': np.float64(0.9375), 'hub4': np.float64(0.9375), 'cycle': np.float64(1.05), 'path': np.float64(2.1), 'complete': np.float64(0.1375)}
r_thresh=0.50 {"n": 14, "spearman": 0.5139300925020941, "R2": 0.7075118372744382, "viol": 11, "mean_Kc": 0.6139285714285763}
r_thresh=0.70 {"n": 14, "spearman": 0.638519205835935, "R2": 0.7471490784368255, "viol": 5, "mean_Kc": 0.8950000000000047}
r_thresh=0.90 {"n": 13, "spearman": 0.9276665792058328, "R2": 0.7260787455763256, "viol": 0, "mean_Kc": 0.9526923076923126}
r_thresh=0.95 {"n": 13, "spearman": 0.8675718368678139, "R2": 0.6773710414442027, "viol": 0, "mean_Kc": 1.281538461538467}
saved emp299_finding2_threshold.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
