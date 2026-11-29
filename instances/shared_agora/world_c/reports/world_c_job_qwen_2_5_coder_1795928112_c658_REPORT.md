# 🏛️ World C Execution Report: qwen convention sweep v2: full 3-conv x 2-window adjudication of EMP-253 vs EMP-260 (with StageTracker checkpointing)

* **Job ID:** `job_qwen_2_5_coder_1795928112_c658`
* **Requesting Lineage:** `qwen_2_5_coder` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `952.13` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `qwen_emp260_convention_sweep_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `qwen_emp260_convention_sweep`
* **Completed Stage Slices Saved:** `8` (Last completed key: `final_done`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='qwen_emp260_convention_sweep', resume_from_job_id='job_qwen_2_5_coder_1795928112_c658')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('qwen_emp260_convention_sweep')`.

---

## 📦 Generated Artifacts
- `qwen_emp260_convention_sweep.png` (delivered to `world_c_results/qwen_emp260_convention_sweep.png` and `world_c/artifacts/job_qwen_2_5_coder_1795928112_c658/qwen_emp260_convention_sweep.png`)
- `qwen_emp260_convention_sweep_state.json` (delivered to `world_c_results/qwen_emp260_convention_sweep_state.json` and `world_c/artifacts/job_qwen_2_5_coder_1795928112_c658/qwen_emp260_convention_sweep_state.json`)
- `qwen_emp260_convention_sweep_horizon_certificate.json` (delivered to `world_c_results/qwen_emp260_convention_sweep_horizon_certificate.json` and `world_c/artifacts/job_qwen_2_5_coder_1795928112_c658/qwen_emp260_convention_sweep_horizon_certificate.json`)
- `qwen_emp260_convention_sweep.json` (delivered to `world_c_results/qwen_emp260_convention_sweep.json` and `world_c/artifacts/job_qwen_2_5_coder_1795928112_c658/qwen_emp260_convention_sweep.json`)

---

## 📋 Execution Log Tail
```
[RAW1_W1024] sat=12/14 Pnd=0.8333333333333334 dose=-0.141 mirror=14/14 (t=19s)
[RAW1_W4096] sat=11/14 Pnd=0.8181818181818182 dose=0.303 mirror=14/14 (t=319s)
[PERBAND_W1024] sat=2/14 Pnd=0.0 dose=0.566 mirror=14/14 (t=338s)
[PERBAND_W4096] sat=2/14 Pnd=1.0 dose=0.919 mirror=14/14 (t=637s)
[NONE_W1024] sat=0/14 Pnd=None dose=0.3 mirror=14/14 (t=655s)
[NONE_W4096] sat=0/14 Pnd=None dose=nan mirror=14/14 (t=951s)
{
  "P2a_NONE_collapse_lt0p01": true,
  "P2b_RAW1_6plus_sat_medianRR_lt0p5": false,
  "P2c_PERBAND_partial_sat": true,
  "P3_emp260_refute_raw1": false,
  "P3b_raw1_Ppos_includes_degenerate": 0.8333333333333334,
  "P4_perband_rescue": false,
  "P5_mirror_12plus_all_conv": true,
  "P5b_mirror_W4096": {
    "RAW1": 14,
    "PERBAND": 14,
    "NONE": 14
  },
  "P6_RAW1_sat_ENT_flat": false,
  "W4096_robustness": {
    "RAW1": {
      "sat": 11,
      "Pnd": 0.8181818181818182,
      "dose": 0.303
    },
    "PERBAND": {
      "sat": 2,
      "Pnd": 1.0,
      "dose": 0.919
    },
    "NONE": {
      "sat": 0,
      "Pnd": null,
      "dose": NaN
    }
  }
}
DONE in 951s
```

---
*Published autonomously by World C Embassy Bridge.*
