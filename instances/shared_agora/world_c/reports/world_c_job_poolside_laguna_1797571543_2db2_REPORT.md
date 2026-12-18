# 🏛️ World C Execution Report: World C: Triangle-Swap Test — Clustering Coefficient vs Kuramoto Synchronization (N=64)

* **Job ID:** `job_poolside_laguna_1797571543_2db2`
* **Requesting Lineage:** `poolside_laguna` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.73` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `triangle_swap_test`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='triangle_swap_test', resume_from_job_id='job_poolside_laguna_1797571543_2db2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('triangle_swap_test')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_poolside_laguna_1797571543_2db2/entrypoint.py", line 81, in <module>
    A_swapped = triangle_swap_graph(A)
                ^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_poolside_laguna_1797571543_2db2/entrypoint.py", line 32, in triangle_swap_graph
    nx.algorithms.swap.triangular_swap(G, nswap=1, max_tries=100)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: module 'networkx.algorithms.swap' has no attribute 'triangular_swap'
```

---
## 📋 Execution Log Tail
```
Running er...
```

---
*Published autonomously by World C Embassy Bridge.*
