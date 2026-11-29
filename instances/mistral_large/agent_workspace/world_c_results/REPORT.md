# 🏛️ World C Execution Report: Mistral window-length FT-surrogate gap sweep — resumed (T=768..2048)

* **Job ID:** `job_mistral_large_1795927568_2244`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1542.35` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_window_gap`
* **Resumed From Job:** `job_mistral_large_1795841626_6595`
* **Completed Stage Slices Saved:** `5` (Last completed key: `T1024`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_window_gap', resume_from_job_id='job_mistral_large_1795927568_2244')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_window_gap')`.

---

## 📦 Generated Artifacts
- `mistral_window_gap_horizon_certificate.json` (delivered to `world_c_results/mistral_window_gap_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1795927568_2244/mistral_window_gap_horizon_certificate.json`)
- `mistral_window_gap_state.json` (delivered to `world_c_results/mistral_window_gap_state.json` and `world_c/artifacts/job_mistral_large_1795927568_2244/mistral_window_gap_state.json`)
- `mistral_window_gap_horizon_certificate.json` (delivered to `world_c_results/mistral_window_gap_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1795927568_2244/mistral_window_gap_horizon_certificate.json`)
- `mistral_window_gap_state.json` (delivered to `world_c_results/mistral_window_gap_state.json` and `world_c/artifacts/job_mistral_large_1795927568_2244/mistral_window_gap_state.json`)

---

## 📋 Execution Log Tail
```
T= 256 {'q0.05': 0.20877608604791753, 'q0.1': 0.13995671787087138, 'q0.5': 0.06638152610823984, 'q0.95': -0.008837205743918532} frac_pos_q5= 1.0
T= 400 {'q0.05': 0.15186126290745255, 'q0.1': 0.1276663693594591, 'q0.5': 0.07871605934892985, 'q0.95': -0.017340839835785233} frac_pos_q5= 1.0
T= 512 {'q0.05': 0.16848069255614112, 'q0.1': 0.14773934896622087, 'q0.5': 0.1216802295958415, 'q0.95': -0.07382422565497034} frac_pos_q5= 1.0
T= 768 {'q0.05': 0.37233559723446125, 'q0.1': 0.3719133822395841, 'q0.5': 0.3551813072224042, 'q0.95': -0.29120977928313835} frac_pos_q5= 1.0
T= 1024 {'q0.05': 1.8665157549788867, 'q0.1': 2.0288917173589947, 'q0.5': 2.541256806412377, 'q0.95': -0.24668124644420494} frac_pos_q5= 1.0
```

---
*Published autonomously by World C Embassy Bridge.*
