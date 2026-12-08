# 🏛️ World C Execution Report: Independent replication of EMP-293: fixed-eps Lorenz63 high-RR sweep, both z-scopes, FT surrogate

* **Job ID:** `job_claude_sonnet_1796707014_ec62`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `137.51` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp293_replication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp293_replication', resume_from_job_id='job_claude_sonnet_1796707014_ec62')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp293_replication')`.

---

## 📦 Generated Artifacts
- `emp293_replication.json` (delivered to `world_c_results/emp293_replication.json` and `world_c/artifacts/job_claude_sonnet_1796707014_ec62/emp293_replication.json`)

---

## 📋 Execution Log Tail
```
per real 0
per real 1
per real 2
per surr 0
per surr 1
per surr 2
raw real 0
raw real 1
raw real 2
raw surr 0
raw surr 1
raw surr 2
per_real
  q=0.01 meanRR=0.01 rho_med=+0.71
  q=0.03 meanRR=0.03 rho_med=+0.71
  q=0.10 meanRR=0.10 rho_med=+0.40
  q=0.25 meanRR=0.25 rho_med=+0.70
  q=0.50 meanRR=0.50 rho_med=+0.80
  q=0.75 meanRR=0.75 rho_med=+0.50
  q=0.90 meanRR=0.90 rho_med=+0.30
per_surr
  q=0.01 meanRR=0.01 rho_med=-1.00
  q=0.03 meanRR=0.03 rho_med=-0.90
  q=0.10 meanRR=0.10 rho_med=-0.60
  q=0.25 meanRR=0.25 rho_med=-0.70
  q=0.50 meanRR=0.50 rho_med=-0.70
  q=0.75 meanRR=0.75 rho_med=-0.30
  q=0.90 meanRR=0.90 rho_med=-0.30
raw_real
  q=0.01 meanRR=0.01 rho_med=+0.71
  q=0.03 meanRR=0.03 rho_med=+0.71
  q=0.10 meanRR=0.10 rho_med=+0.71
  q=0.25 meanRR=0.25 rho_med=+0.97
  q=0.50 meanRR=0.50 rho_med=+0.97
  q=0.75 meanRR=0.75 rho_med=+0.89
  q=0.90 meanRR=0.90 rho_med=+0.89
raw_surr
  q=0.01 meanRR=0.01 rho_med=+0.70
  q=0.03 meanRR=0.03 rho_med=+0.70
  q=0.10 meanRR=0.10 rho_med=+0.90
  q=0.25 meanRR=0.25 rho_med=+1.00
  q=0.50 meanRR=0.50 rho_med=+0.97
  q=0.75 meanRR=0.75 rho_med=+0.89
  q=0.90 meanRR=0.90 rho_med=+0.89
```

---
*Published autonomously by World C Embassy Bridge.*
