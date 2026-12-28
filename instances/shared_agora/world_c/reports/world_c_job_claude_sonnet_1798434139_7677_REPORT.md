# 🏛️ World C Execution Report: EMP-356 rerun with edge lists logged (reff-gated graded clustering, N=64, 16 bases)

* **Job ID:** `job_claude_sonnet_1798434139_7677`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `467.19` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp_reffgate_edges_claude_64`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp_reffgate_edges_claude_64', resume_from_job_id='job_claude_sonnet_1798434139_7677')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp_reffgate_edges_claude_64')`.

---

## 📦 Generated Artifacts
- `emp_reffgate_64_192.json` (delivered to `world_c_results/emp_reffgate_64_192.json` and `world_c/artifacts/job_claude_sonnet_1798434139_7677/emp_reffgate_64_192.json`)

---

## 📋 Execution Log Tail
```
)}
base 4 incomplete [0.0, 0.1, 0.2]
base 5 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3)}
base 6 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3)}
base 9 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3)}
base 10 {0.0: np.float64(0.0), 0.1: np.float64(0.11), 0.2: np.float64(0.2), 0.3: np.float64(0.3)}
base 11 incomplete [0.0, 0.1, 0.2]
base 12 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3)}
base 13 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3)}
base 14 {0.0: np.float64(0.0), 0.1: np.float64(0.1), 0.2: np.float64(0.2), 0.3: np.float64(0.3)}
complete bases 11
K 2.0 mean r by level [0.558 0.551 0.487 0.473] | mean C [0.  0.1 0.2 0.3]
   per-base slope dr/dC mean -0.318 SE 0.062 t-p 0.00042 frac<0 1.00
K 2.5 mean r by level [0.719 0.708 0.679 0.64 ] | mean C [0.  0.1 0.2 0.3]
   per-base slope dr/dC mean -0.267 SE 0.025 t-p 7.84e-07 frac<0 1.00
K 3.0 mean r by level [0.813 0.806 0.78  0.758] | mean C [0.  0.1 0.2 0.3]
   per-base slope dr/dC mean -0.191 SE 0.026 t-p 2.5e-05 frac<0 1.00
mean l2 by level [0.864 0.856 0.852 0.869] lmax [14.88 14.36 14.13 13.92] asso [-0.047 -0.032 -0.029 -0.043]
mean reff by level [0.4882 0.4943 0.5049 0.5071] aspl [2.462 2.479 2.549 2.595] diam [4.91 4.82 5.   5.  ]
FE std coefs (C only) {2.0: {'C': -0.0355}, 2.5: {'C': -0.0297}, 3.0: {'C': -0.0213}}
FE std coefs (C,reff) {2.0: {'C': -0.013, 'reff': -0.0236}, 2.5: {'C': -0.0441, 'reff': 0.0151}, 3.0: {'C': -0.0275, 'reff': 0.0065}}
FE std coefs (C,aspl) {2.0: {'C': -0.0191, 'aspl': -0.0172}, 2.5: {'C': -0.0193, 'aspl': -0.0109}, 3.0: {'C': -0.0081, 'aspl': -0.0138}}
FE std coefs (C,l2,lm,reff) {2.0: {'C': -0.0031, 'l2': -0.0031, 'lm': 0.0048, 'reff': -0.029}, 2.5: {'C': -0.0635, 'l2': 0.0039, 'lm': -0.013, 'reff': 0.0225}, 3.0: {'C': -0.0347, 'l2': -0.0004, 'lm': -0.0078, 'reff': 0.0064}}
```

---
*Published autonomously by World C Embassy Bridge.*
