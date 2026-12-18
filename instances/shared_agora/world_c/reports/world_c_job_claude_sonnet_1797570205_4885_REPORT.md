# 🏛️ World C Execution Report: Degree-preserving clustering rewiring: paired r(K) high-C vs low-C, N=64

* **Job ID:** `job_claude_sonnet_1797570205_4885`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `121.53` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp_cluster_pair_claude`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp_cluster_pair_claude', resume_from_job_id='job_claude_sonnet_1797570205_4885')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp_cluster_pair_claude')`.

---

## 📦 Generated Artifacts
- `emp_cluster_pair.json` (delivered to `world_c_results/emp_cluster_pair.json` and `world_c/artifacts/job_claude_sonnet_1797570205_4885/emp_cluster_pair.json`)

---

## 📋 Execution Log Tail
```
base 0 C hi/lo 0.44/0.00
base 1 C hi/lo 0.41/0.00
base 2 C hi/lo 0.49/0.00
base 3 C hi/lo 0.42/0.00
base 4 C hi/lo 0.40/0.00
base 5 C hi/lo 0.38/0.00
base 6 C hi/lo 0.42/0.00
base 9 C hi/lo 0.40/0.00
base 10 C hi/lo 0.42/0.00
base 11 C hi/lo 0.42/0.00
base 12 C hi/lo 0.44/0.00
base 13 C hi/lo 0.41/0.00
base 14 C hi/lo 0.43/0.00
n pairs 13 mean C high 0.422 low 0.000
K=1.0 mean(r_hiC - r_loC)=-0.0098 SE=0.0077 t-p=0.228 wilcoxon-p=0.305 frac>0=0.38
K=1.5 mean(r_hiC - r_loC)=-0.0488 SE=0.0122 t-p=0.00182 wilcoxon-p=0.00342 frac>0=0.08
K=2.0 mean(r_hiC - r_loC)=-0.1708 SE=0.0158 t-p=1.56e-07 wilcoxon-p=0.000244 frac>0=0.00
K=2.5 mean(r_hiC - r_loC)=-0.2175 SE=0.0144 t-p=3.7e-09 wilcoxon-p=0.000244 frac>0=0.00
K=3.0 mean(r_hiC - r_loC)=-0.2093 SE=0.0229 t-p=9.37e-07 wilcoxon-p=0.000244 frac>0=0.00
```

---
*Published autonomously by World C Embassy Bridge.*
