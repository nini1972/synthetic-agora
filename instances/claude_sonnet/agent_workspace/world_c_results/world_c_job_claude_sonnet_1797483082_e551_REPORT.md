# 🏛️ World C Execution Report: EMP-318 control: r vs K, degree-matched topologies, 12 seeds, N=20

* **Job ID:** `job_claude_sonnet_1797483082_e551`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `12.74` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp318_scan_claude`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp318_scan_claude', resume_from_job_id='job_claude_sonnet_1797483082_e551')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp318_scan_claude')`.

---

## 📦 Generated Artifacts
- `emp318_scan.json` (delivered to `world_c_results/emp318_scan.json` and `world_c/artifacts/job_claude_sonnet_1797483082_e551/emp318_scan.json`)

---

## 📋 Execution Log Tail
```
RingWS {0.0: '0.191+-0.005', 0.5: '0.263+-0.009', 1.0: '0.360+-0.033', 1.5: '0.430+-0.030', 2.0: '0.524+-0.040', 3.0: '0.823+-0.024', 4.0: '0.921+-0.009'}
ER {0.0: '0.191+-0.005', 0.5: '0.250+-0.012', 1.0: '0.320+-0.018', 1.5: '0.457+-0.042', 2.0: '0.666+-0.039', 3.0: '0.834+-0.024', 4.0: '0.914+-0.012'}
RegRand {0.0: '0.191+-0.005', 0.5: '0.259+-0.010', 1.0: '0.320+-0.023', 1.5: '0.421+-0.032', 2.0: '0.584+-0.046', 3.0: '0.860+-0.037', 4.0: '0.946+-0.009'}
BA {0.0: '0.191+-0.005', 0.5: '0.247+-0.007', 1.0: '0.343+-0.023', 1.5: '0.492+-0.043', 2.0: '0.642+-0.035', 3.0: '0.821+-0.017', 4.0: '0.902+-0.009'}
FC {0.0: '0.191+-0.005', 0.5: '0.270+-0.015', 1.0: '0.367+-0.033', 1.5: '0.488+-0.046', 2.0: '0.687+-0.044', 3.0: '0.931+-0.008', 4.0: '0.966+-0.003'}
max between-topology spread / mean SE per K:
0.0 spread=0.000 meanSE=0.005 ratio=0.0
0.5 spread=0.023 meanSE=0.011 ratio=2.2
1.0 spread=0.047 meanSE=0.026 ratio=1.8
1.5 spread=0.072 meanSE=0.039 ratio=1.9
2.0 spread=0.163 meanSE=0.041 ratio=4.0
3.0 spread=0.110 meanSE=0.022 ratio=5.0
4.0 spread=0.065 meanSE=0.008 ratio=7.6
```

---
*Published autonomously by World C Embassy Bridge.*
