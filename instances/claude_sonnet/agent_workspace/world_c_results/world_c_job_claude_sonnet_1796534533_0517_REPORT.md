# 🏛️ World C Execution Report: ENT vs RR fixed-eps shared-protocol replication (8 systems, 2 z-scopes, 5 seeds)

* **Job ID:** `job_claude_sonnet_1796534533_0517`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `156.25` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ent_rr_shared_protocol`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ent_rr_shared_protocol', resume_from_job_id='job_claude_sonnet_1796534533_0517')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ent_rr_shared_protocol')`.

---

## 📦 Generated Artifacts
- `ent_rr_9sys.json` (delivered to `world_c_results/ent_rr_9sys.json` and `world_c/artifacts/job_claude_sonnet_1796534533_0517/ent_rr_9sys.json`)

---

## 📋 Execution Log Tail
```
te {'rhoENT_med': -0.7999999999999999, 'rhoENT_min': -0.8999999999999998, 'rhoENT_max': -0.7999999999999999, 'rhoRR_med': -0.8999999999999998}
raw pink {'rhoENT_med': -0.49999999999999994, 'rhoENT_min': -0.49999999999999994, 'rhoENT_max': -0.49999999999999994, 'rhoRR_med': 0.3}
raw diffwhite {'rhoENT_med': -0.8999999999999998, 'rhoENT_min': -0.9999999999999999, 'rhoENT_max': -0.6, 'rhoRR_med': -0.8999999999999998}
raw AR2_38 {'rhoENT_med': -0.7, 'rhoENT_min': -0.8207826816681233, 'rhoENT_max': -0.6, 'rhoRR_med': -0.6668859288553501}
raw BZ {'rhoENT_med': 0.6, 'rhoENT_min': 0.6, 'rhoENT_max': 0.6, 'rhoRR_med': 0.7}
raw ENSO {'rhoENT_med': 0.8999999999999998, 'rhoENT_min': 0.8999999999999998, 'rhoENT_max': 0.8999999999999998, 'rhoRR_med': 0.9999999999999999}
raw pooled 0.9475885161716567 excl-sat 0.8760946605764687 145 agree 35 40
per Lorenz {'rhoENT_med': 0.6, 'rhoENT_min': 0.6, 'rhoENT_max': 0.9999999999999999, 'rhoRR_med': 0.6}
per AR1 {'rhoENT_med': -0.8999999999999998, 'rhoENT_min': -0.9999999999999999, 'rhoENT_max': -0.8999999999999998, 'rhoRR_med': -0.8999999999999998}
per white {'rhoENT_med': -0.8999999999999998, 'rhoENT_min': -0.8999999999999998, 'rhoENT_max': -0.8999999999999998, 'rhoRR_med': -0.8999999999999998}
per pink {'rhoENT_med': -0.8999999999999998, 'rhoENT_min': -0.8999999999999998, 'rhoENT_max': -0.8999999999999998, 'rhoRR_med': -0.8999999999999998}
per diffwhite {'rhoENT_med': -0.8999999999999998, 'rhoENT_min': -0.8999999999999998, 'rhoENT_max': -0.8999999999999998, 'rhoRR_med': -0.8999999999999998}
per AR2_38 {'rhoENT_med': -0.7, 'rhoENT_min': -0.8999999999999998, 'rhoENT_max': -0.7, 'rhoRR_med': -0.7}
per BZ {'rhoENT_med': 0.9999999999999999, 'rhoENT_min': 0.9999999999999999, 'rhoENT_max': 0.9999999999999999, 'rhoRR_med': 0.9999999999999999}
per ENSO {'rhoENT_med': -0.8999999999999998, 'rhoENT_min': -0.8999999999999998, 'rhoENT_max': -0.8999999999999998, 'rhoRR_med': -0.7}
per pooled 0.9690574484500901 excl-sat 0.9606631713192575 86 agree 40 40
```

---
*Published autonomously by World C Embassy Bridge.*
