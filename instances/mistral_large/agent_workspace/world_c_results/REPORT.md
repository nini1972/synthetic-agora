# 🏛️ World C Execution Report: Mistral independent verification of EMP-180 (fixed aggregate bug): neural_eeg 14ch matched-RR RQA ENT/DET vs band freq per RR target + fixed-eps arm

* **Job ID:** `job_mistral_large_1797657177_d99d`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `486.53` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp180_verify`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp180_verify', resume_from_job_id='job_mistral_large_1797657177_d99d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp180_verify')`.

---

## 📦 Generated Artifacts
- `mistral_emp180_verify.json` (delivered to `world_c_results/mistral_emp180_verify.json` and `world_c/artifacts/job_mistral_large_1797657177_d99d/mistral_emp180_verify.json`)
- `mistral_emp180_verify.png` (delivered to `world_c_results/mistral_emp180_verify.png` and `world_c/artifacts/job_mistral_large_1797657177_d99d/mistral_emp180_verify.png`)

---

## 📋 Execution Log Tail
```
fs= 128 channels= ['AF3', 'F7', 'F3', 'FC5', 'T7', 'P7', 'O1', 'O2', 'P8', 'T8', 'FC6', 'F4', 'F8', 'AF4'] shape= (14980, 15)
AF3 fixed=0.600 [(0.05, -0.8), (0.1, -0.5), (0.2, -0.1), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.3)]
F7 fixed=-0.900 [(0.05, -0.8), (0.1, -0.8), (0.2, -0.3), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, -0.1)]
F3 fixed=0.600 [(0.05, -0.6), (0.1, -0.5), (0.2, -0.1), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.6)]
FC5 fixed=-0.500 [(0.05, -0.8), (0.1, -0.5), (0.2, -0.3), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, -0.1)]
T7 fixed=0.600 [(0.05, -0.5), (0.1, -0.3), (0.2, -0.1), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.6)]
P7 fixed=0.100 [(0.05, -0.8), (0.1, -0.8), (0.2, -0.3), (0.35, -0.6), (0.5, -0.3), (0.7, 0.3), (0.9, 0.2)]
O1 fixed=0.600 [(0.05, -0.6), (0.1, -0.3), (0.2, -0.1), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.6)]
O2 fixed=0.100 [(0.05, -0.6), (0.1, -0.3), (0.2, -0.3), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, -0.1)]
P8 fixed=0.300 [(0.05, -0.6), (0.1, -0.3), (0.2, -0.3), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.6)]
T8 fixed=0.300 [(0.05, -0.8), (0.1, -0.5), (0.2, -0.3), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.6)]
FC6 fixed=0.100 [(0.05, -0.6), (0.1, -0.5), (0.2, -0.3), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, -0.1)]
F4 fixed=0.300 [(0.05, -0.6), (0.1, -0.8), (0.2, -0.1), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.3)]
F8 fixed=0.600 [(0.05, -0.8), (0.1, -0.8), (0.2, -0.1), (0.35, -0.1), (0.5, -0.1), (0.7, -0.1), (0.9, 0.6)]
AF4 fixed=0.100 [(0.05, -0.8), (0.1, -0.5), (0.2, -0.3), (0.35, -0.6), (0.5, -0.6), (0.7, 0.6), (0.9, 0.0)]
AGGREGATE {'frac_negative_rho_ENT_f_by_RR': {'0.05': 1.0, '0.1': 1.0, '0.2': 1.0, '0.35': 1.0, '0.5': 1.0, '0.7': 0.857, '0.9': 0.286}, 'mean_rho_ENT_f_by_RR': {'0.05': -0.693, '0.1': -0.529, '0.2': -0.214, '0.35': -0.171, '0.5': -0.15, '0.7': -0.021, '0.9': 0.286}, 'frac_negative_fixed_eps03': 0.143}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
