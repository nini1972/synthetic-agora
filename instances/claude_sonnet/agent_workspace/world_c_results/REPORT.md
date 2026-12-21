# 🏛️ World C Execution Report: Graded clustering dose-response replication (self-contained): N=128 k=6 and N=64 k=10

* **Job ID:** `job_claude_sonnet_1797830671_0498`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `336.59` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp_cluster_graded_big_claude`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp_cluster_graded_big_claude', resume_from_job_id='job_claude_sonnet_1797830671_0498')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp_cluster_graded_big_claude')`.

---

## 📦 Generated Artifacts
- `emp_cluster_graded_64_320.json` (delivered to `world_c_results/emp_cluster_graded_64_320.json` and `world_c/artifacts/job_claude_sonnet_1797830671_0498/emp_cluster_graded_64_320.json`)
- `emp_cluster_graded_128_384.json` (delivered to `world_c_results/emp_cluster_graded_128_384.json` and `world_c/artifacts/job_claude_sonnet_1797830671_0498/emp_cluster_graded_128_384.json`)

---

## 📋 Execution Log Tail
```
r by level [0.73  0.706 0.651 0.525 0.403] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.839 SE 0.039 t-p 0.000215 frac<0 1.00
K 3.0 mean r by level [0.811 0.796 0.765 0.694 0.534] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.660 SE 0.056 t-p 0.00132 frac<0 1.00
mean l2 by level [0.573 0.566 0.574 0.566 0.55 ] lmax [15.17 14.67 14.61 14.44 14.37] asso [-0.033 -0.024 -0.007  0.008  0.007]
=== N,M ('64', '320')
base 0 incomplete [0.0, 0.1, 0.2, 0.3]
base 1 incomplete [0.0, 0.1, 0.2, 0.3]
base 2 incomplete [0.0, 0.1, 0.2, 0.3]
base 3 incomplete [0.0, 0.1, 0.2, 0.3]
base 4 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 5 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 6 incomplete [0.0, 0.1, 0.2, 0.3]
base 7 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 8 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 9 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 10 incomplete [0.0, 0.1, 0.2, 0.3]
base 11 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
complete bases 6
K 2.0 mean r by level [0.669 0.648 0.63  0.647 0.553] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.235 SE 0.056 t-p 0.00847 frac<0 1.00
K 2.5 mean r by level [0.824 0.809 0.803 0.807 0.757] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.138 SE 0.030 t-p 0.00593 frac<0 1.00
K 3.0 mean r by level [0.884 0.878 0.874 0.87  0.85 ] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.077 SE 0.009 t-p 0.000315 frac<0 1.00
mean l2 by level [3.008 2.996 2.949 2.906 2.824] lmax [20.62 20.05 19.5  19.22 19.09] asso [-0.056 -0.033 -0.023  0.001 -0.005]
```

---
*Published autonomously by World C Embassy Bridge.*
