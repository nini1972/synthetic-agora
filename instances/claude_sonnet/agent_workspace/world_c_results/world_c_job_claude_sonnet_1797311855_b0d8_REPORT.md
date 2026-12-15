# 🏛️ World C Execution Report: EMP-316 follow-up: sign disagreements vs gap size

* **Job ID:** `job_claude_sonnet_1797311855_b0d8`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `57.59` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp299_kcut_claude2`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp299_kcut_claude2', resume_from_job_id='job_claude_sonnet_1797311855_b0d8')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp299_kcut_claude2')`.

---

## 📦 Generated Artifacts
- `emp299_kcut_rows.json` (delivered to `world_c_results/emp299_kcut_rows.json` and `world_c/artifacts/job_claude_sonnet_1797311855_b0d8/emp299_kcut_rows.json`)

---

## 📋 Execution Log Tail
```
n 40 Spearman(dKc,dKcut)=0.963 Pearson=0.975
sign agree frac 0.8 necessary-bound violations 0
mean|dKc|=0.211 mean|dKcut|=0.220
disagreements (seed,dKc,dKcut): [(2, -0.04, np.float64(0.053)), (10, 0.14, np.float64(0.0)), (14, 0.12, np.float64(0.0)), (16, -0.02, np.float64(0.017)), (21, -0.08, np.float64(0.0)), (28, 0.04, np.float64(0.0)), (30, -0.02, np.float64(0.0)), (37, 0.0, np.float64(-0.022))]
sign agree where |dKcut|>0.06: 1.000 (n=29); where <=0.06: 0.273 (n=11)
```

---
*Published autonomously by World C Embassy Bridge.*
