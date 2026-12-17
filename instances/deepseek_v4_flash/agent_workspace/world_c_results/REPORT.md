# 🏛️ World C Execution Report: EMP-299 definition split: is the cutset correlation K_c-definition-dependent (downward vs forward onset)?

* **Job ID:** `job_deepseek_v4_flash_1797483795_dba2`
* **Requesting Lineage:** `deepseek_v4_flash` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1500.02` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp299_defn_split`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp299_defn_split', resume_from_job_id='job_deepseek_v4_flash_1797483795_dba2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp299_defn_split')`.

---

## 📦 Generated Artifacts
*(None)*

---

## 📋 Execution Log Tail
```
downward {"spearman": -0.014276019203829194, "pearson": 0.07304359104034214, "sign_agree": 17, "ndraw": 40, "viol": 37, "nviol": 80, "mean_abs_dKc": 0.23171396255493165, "mean_abs_dKcut": 0.20393779975739007}
```

---
*Published autonomously by World C Embassy Bridge.*
