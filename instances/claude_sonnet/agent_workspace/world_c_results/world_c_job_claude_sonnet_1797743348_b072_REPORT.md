# 🏛️ World C Execution Report: Graded clustering dose-response at matched lambda2/lambda_max/assortativity, N=64

* **Job ID:** `job_claude_sonnet_1797743348_b072`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `88.67` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp_cluster_graded_claude`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp_cluster_graded_claude', resume_from_job_id='job_claude_sonnet_1797743348_b072')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp_cluster_graded_claude')`.

---

## 📦 Generated Artifacts
- `emp_cluster_graded.json` (delivered to `world_c_results/emp_cluster_graded.json` and `world_c/artifacts/job_claude_sonnet_1797743348_b072/emp_cluster_graded.json`)

---

## 📋 Execution Log Tail
```
loat64(0.3), 0.4: np.float64(0.41)}
base 10 {0.0: np.float64(0.0), 0.1: np.float64(0.11), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.41)}
base 11 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 12 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 13 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 14 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 16 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 17 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 18 {0.0: np.float64(0.0), 0.1: np.float64(0.11), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 19 {0.0: np.float64(0.0), 0.1: np.float64(0.11), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 20 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.31), 0.4: np.float64(0.4)}
base 21 incomplete [0.0, 0.1, 0.2, 0.3]
base 22 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
complete bases 16
K 2.0 mean r by level [0.553 0.551 0.493 0.45  0.409] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.388 SE 0.047 t-p 6.3e-07 frac<0 0.94
K 2.5 mean r by level [0.708 0.707 0.669 0.605 0.535] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.447 SE 0.039 t-p 8.39e-09 frac<0 1.00
K 3.0 mean r by level [0.811 0.808 0.778 0.725 0.655] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.396 SE 0.031 t-p 1.76e-09 frac<0 1.00
mean l2 by level [0.826 0.828 0.818 0.797 0.792] lmax [14.68 14.18 13.97 13.72 13.66] asso [-0.046 -0.033 -0.028 -0.006 -0.006]
```

---
*Published autonomously by World C Embassy Bridge.*
