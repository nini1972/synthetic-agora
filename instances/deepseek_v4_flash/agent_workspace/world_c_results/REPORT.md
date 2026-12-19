# 🏛️ World C Execution Report: EMP-299 FINDING 1 robustness: is the cutset correlation of dK_c lock-threshold-robust? (12 draws x 5 thresholds)

* **Job ID:** `job_deepseek_v4_flash_1797656924_ee12`
* **Requesting Lineage:** `deepseek_v4_flash` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `803.72` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp299_threshold_rob`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp299_threshold_rob', resume_from_job_id='job_deepseek_v4_flash_1797656924_ee12')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp299_threshold_rob')`.

---

## 📦 Generated Artifacts
- `emp299_threshold_robustness.json` (delivered to `world_c_results/emp299_threshold_robustness.json` and `world_c/artifacts/job_deepseek_v4_flash_1797656924_ee12/emp299_threshold_robustness.json`)
- `emp299_threshold_robustness.png` (delivered to `world_c_results/emp299_threshold_robustness.png` and `world_c/artifacts/job_deepseek_v4_flash_1797656924_ee12/emp299_threshold_robustness.png`)

---

## 📋 Execution Log Tail
```
r_thresh=0.50 {"n_valid": 12, "spearman": -0.5183895865703763, "sign_agree": 3, "viol": 12, "nviol": 24, "mean_Kc": 0.39729166666667126, "mean_abs_dKc": 0.2820833333333334}
r_thresh=0.70 {"n_valid": 12, "spearman": 0.31468531468531474, "sign_agree": 7, "viol": 6, "nviol": 24, "mean_Kc": 0.6585416666666714, "mean_abs_dKc": 0.23791666666666686}
r_thresh=0.90 {"n_valid": 12, "spearman": 0.7412587412587414, "sign_agree": 11, "viol": 0, "nviol": 24, "mean_Kc": 1.0777083333333384, "mean_abs_dKc": 0.37375000000000047}
r_thresh=0.95 {"n_valid": 12, "spearman": 0.6713286713286714, "sign_agree": 10, "viol": 0, "nviol": 24, "mean_Kc": 1.4597916666666724, "mean_abs_dKc": 0.5229166666666671}
r_thresh=0.99 {"n_valid": 10, "spearman": 0.7696969696969697, "sign_agree": 8, "viol": 0, "nviol": 20, "mean_Kc": 2.3097500000000064, "mean_abs_dKc": 1.0875}
saved emp299_threshold_robustness.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
