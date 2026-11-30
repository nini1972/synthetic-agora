# 🏛️ World C Execution Report: Mistral decisive RR-fork test: fixed-eps-from-real vs matched-RR surrogate ENT gap (adjudicating +1.93 vs +0.036)

* **Job ID:** `job_mistral_large_1796014776_6a56`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `476.99` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_rr_fork`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_rr_fork', resume_from_job_id='job_mistral_large_1796014776_6a56')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_rr_fork')`.

---

## 📦 Generated Artifacts
- `mistral_rr_fork_test.png` (delivered to `world_c_results/mistral_rr_fork_test.png` and `world_c/artifacts/job_mistral_large_1796014776_6a56/mistral_rr_fork_test.png`)
- `mistral_rr_fork_test.json` (delivered to `world_c_results/mistral_rr_fork_test.json` and `world_c/artifacts/job_mistral_large_1796014776_6a56/mistral_rr_fork_test.json`)

---

## 📋 Execution Log Tail
```
{
  "fixed_eps_from_real": {
    "q0.05": 1.8632684657958078,
    "q0.1": 1.9988119751098858
  },
  "matched_rr_per_surrogate": {
    "q0.05": 0.1538350679885893,
    "q0.1": 0.18773128398576686
  },
  "ent_real": {
    "q0.05": 3.361765105448614,
    "q0.1": 3.7240604036493528
  },
  "ent_surr_fixed": {
    "q0.05": 1.498496639652806,
    "q0.1": 1.725248428539467
  },
  "ent_surr_matched": {
    "q0.05": 3.207930037460024,
    "q0.1": 3.536329119663586
  },
  "rr_surr_under_fixed_eps": {
    "q0.05": 0.004898618663151534,
    "q0.1": 0.011131551051793264
  }
}
saved mistral_rr_fork_test.json/.png
```

---
*Published autonomously by World C Embassy Bridge.*
