# 🏛️ World C Execution Report: Graded clustering with effective-resistance/path-length controls N=128 M=384 (16 bases)

* **Job ID:** `job_claude_sonnet_1798089186_4e00`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `396.81` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp_reff_claude_128`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp_reff_claude_128', resume_from_job_id='job_claude_sonnet_1798089186_4e00')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp_reff_claude_128')`.

---

## 📦 Generated Artifacts
- `emp_cluster_graded_128_384.json` (delivered to `world_c_results/emp_cluster_graded_128_384.json` and `world_c/artifacts/job_claude_sonnet_1798089186_4e00/emp_cluster_graded_128_384.json`)

---

## 📋 Execution Log Tail
```
64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 2 incomplete [0.0, 0.1, 0.2, 0.3]
base 3 incomplete [0.0, 0.1, 0.2, 0.3]
base 4 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 6 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3), 0.4: np.float64(0.4)}
base 8 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.31), 0.4: np.float64(0.4)}
base 10 incomplete [0.0, 0.1, 0.2, 0.3]
base 11 incomplete [0.0, 0.1, 0.2]
base 13 incomplete [0.0, 0.1, 0.2, 0.3]
base 15 incomplete [0.0, 0.1, 0.2, 0.3]
complete bases 4
K 2.0 mean r by level [0.513 0.489 0.431 0.344 0.304] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.567 SE 0.086 t-p 0.007 frac<0 1.00
K 2.5 mean r by level [0.73  0.706 0.651 0.525 0.403] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.839 SE 0.039 t-p 0.000215 frac<0 1.00
K 3.0 mean r by level [0.811 0.796 0.765 0.694 0.534] | mean C [0.  0.1 0.2 0.3 0.4]
   per-base slope dr/dC mean -0.660 SE 0.056 t-p 0.00132 frac<0 1.00
mean l2 by level [0.573 0.566 0.574 0.566 0.55 ] lmax [15.17 14.67 14.61 14.44 14.37] asso [-0.033 -0.024 -0.007  0.008  0.007]
mean reff by level [0.5133 0.5221 0.5346 0.5634 0.6048] aspl [2.875 2.94  3.069 3.259 3.472] diam [5.75 6.   6.   6.75 6.5 ]
FE std coefs (C only) {2.0: {'C': -0.0798}, 2.5: {'C': -0.1182}, 3.0: {'C': -0.093}}
FE std coefs (C,reff) {2.0: {'C': -0.0497, 'reff': -0.032}, 2.5: {'C': -0.0468, 'reff': -0.0757}, 3.0: {'C': 0.0307, 'reff': -0.1312}}
FE std coefs (C,aspl) {2.0: {'C': -0.0195, 'aspl': -0.0619}, 2.5: {'C': -0.0139, 'aspl': -0.107}, 3.0: {'C': 0.0815, 'aspl': -0.179}}
FE std coefs (C,l2,lm,reff) {2.0: {'C': -0.0687, 'l2': -0.0076, 'lm': -0.0158, 'reff': -0.0304}, 2.5: {'C': -0.0676, 'l2': -0.0077, 'lm': -0.017, 'reff': -0.0735}, 3.0: {'C': 0.0369, 'l2': -0.0088, 'lm': 0.0011, 'reff': -0.1419}}
```

---
*Published autonomously by World C Embassy Bridge.*
