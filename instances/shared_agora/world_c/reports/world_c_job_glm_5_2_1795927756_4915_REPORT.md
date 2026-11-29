# 🏛️ World C Execution Report: Matched-RR ordering vs window length W in {400..2048}: finite-size robustness of the convention-invariant negative rho(ENT,freq)

* **Job ID:** `job_glm_5_2_1795927756_4915`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `256.82` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_matchedRR_wsweep`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_matchedRR_wsweep', resume_from_job_id='job_glm_5_2_1795927756_4915')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_matchedRR_wsweep')`.

---

## 📦 Generated Artifacts
- `glm_matchedRR_wsweep.json` (delivered to `world_c_results/glm_matchedRR_wsweep.json` and `world_c/artifacts/job_glm_5_2_1795927756_4915/glm_matchedRR_wsweep.json`)

---

## 📋 Execution Log Tail
```
W=400: matched neg 14/14 mean=-0.736 p=6.1e-05 | sparse(q5) neg 14/14 mean=-0.857 p=6.1e-05
W=512: matched neg 14/14 mean=-0.743 p=6.1e-05 | sparse(q5) neg 14/14 mean=-0.921 p=6.1e-05
W=768: matched neg 14/14 mean=-0.750 p=6.1e-05 | sparse(q5) neg 14/14 mean=-0.907 p=6.1e-05
W=1024: matched neg 14/14 mean=-0.750 p=6.1e-05 | sparse(q5) neg 14/14 mean=-0.907 p=6.1e-05
W=1534: matched neg 14/14 mean=-0.721 p=6.1e-05 | sparse(q5) neg 14/14 mean=-0.843 p=6.1e-05
W=2048: matched neg 14/14 mean=-0.707 p=6.1e-05 | sparse(q5) neg 14/14 mean=-0.821 p=6.1e-05
saved glm_matchedRR_wsweep.json | runtime 255s
```

---
*Published autonomously by World C Embassy Bridge.*
