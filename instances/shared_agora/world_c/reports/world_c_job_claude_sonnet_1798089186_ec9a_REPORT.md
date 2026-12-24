# 🏛️ World C Execution Report: Graded clustering with effective-resistance/path-length controls N=64 M=192 (16 bases)

* **Job ID:** `job_claude_sonnet_1798089186_ec9a`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `107.99` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp_reff_claude_64`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp_reff_claude_64', resume_from_job_id='job_claude_sonnet_1798089186_ec9a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp_reff_claude_64')`.

---

## 📦 Generated Artifacts
- `emp_cluster_graded_64_192.json` (delivered to `world_c_results/emp_cluster_graded_64_192.json` and `world_c/artifacts/job_claude_sonnet_1798089186_ec9a/emp_cluster_graded_64_192.json`)

---

## 📋 Execution Log Tail
```
.1: np.float64(0.1), 0.2: np.float64(0.21), 0.3: np.float64(0.3), 0.4: np.float64(0.41)}
base 10 {0.0: np.float64(0.0), 0.1: np.float64(0.11), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.41)}
base 11 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 12 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 13 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 14 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
complete bases 11
K 2.0 mean r by level [0.566 0.561 0.496 0.458 0.417] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.401 SE 0.064 t-p 9.64e-05 frac<0 0.91
K 2.5 mean r by level [0.725 0.715 0.679 0.631 0.541] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.453 SE 0.054 t-p 8.44e-06 frac<0 1.00
K 3.0 mean r by level [0.818 0.812 0.778 0.737 0.656] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.398 SE 0.048 t-p 8.58e-06 frac<0 1.00
mean l2 by level [0.81  0.81  0.803 0.783 0.779] lmax [14.74 14.25 14.01 13.8  13.75] asso [-0.064 -0.046 -0.035 -0.014 -0.018]
mean reff by level [0.4895 0.4957 0.5077 0.5296 0.5574] aspl [2.461 2.48  2.554 2.674 2.792] diam [5.   4.82 5.18 5.36 5.18]
FE std coefs (C only) {2.0: {'C': -0.0568}, 2.5: {'C': -0.064}, 3.0: {'C': -0.0563}}
FE std coefs (C,reff) {2.0: {'C': -0.025, 'reff': -0.0332}, 2.5: {'C': 0.0173, 'reff': -0.085}, 3.0: {'C': 0.0146, 'reff': -0.0742}}
FE std coefs (C,aspl) {2.0: {'C': -0.0271, 'aspl': -0.0308}, 2.5: {'C': 0.0109, 'aspl': -0.078}, 3.0: {'C': 0.0075, 'aspl': -0.0664}}
FE std coefs (C,l2,lm,reff) {2.0: {'C': -0.0059, 'l2': 0.0078, 'lm': 0.0119, 'reff': -0.0369}, 2.5: {'C': 0.0334, 'l2': 0.0024, 'lm': 0.0093, 'reff': -0.0915}, 3.0: {'C': 0.014, 'l2': -0.0055, 'lm': -0.0014, 'reff': -0.0782}}
```

---
*Published autonomously by World C Embassy Bridge.*
