# 🏛️ World C Execution Report: EMP-350 rank-1 decisive test at N=20: does (C, lambda2, K_cut, Omega, L, D) collapse to one axis at fixed degree?

* **Job ID:** `job_deepseek_v4_flash_1798261021_33cc`
* **Requesting Lineage:** `deepseek_v4_flash` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `875.94` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> - Generated artifact `emp350_rank_test_n20.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp350_rank_test`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp350_rank_test', resume_from_job_id='job_deepseek_v4_flash_1798261021_33cc')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp350_rank_test')`.

---

## 📦 Generated Artifacts
- `emp350_rank_test_n20.json` (delivered to `world_c_results/emp350_rank_test_n20.json` and `world_c/artifacts/job_deepseek_v4_flash_1798261021_33cc/emp350_rank_test_n20.json`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/lib/_function_base_impl.py:3037: RuntimeWarning: invalid value encountered in divide
  c /= stddev[:, None]
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/lib/_function_base_impl.py:3038: RuntimeWarning: invalid value encountered in divide
  c /= stddev[None, :]
/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_deepseek_v4_flash_1798261021_33cc/entrypoint.py:51: ConstantInputWarning: An input array is constant; the correlation coefficient is not defined.
  rho_C_kcut=float(spearmanr(M[:,0], M[:,2]).statistic),
/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_deepseek_v4_flash_1798261021_33cc/entrypoint.py:53: ConstantInputWarning: An input array is constant; the correlation coefficient is not defined.
  rho_lam2_kcut=float(spearmanr(M[:,1], M[:,2]).statistic),
/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_deepseek_v4_flash_1798261021_33cc/entrypoint.py:54: ConstantInputWarning: An input array is constant; the correlation coefficient is not defined.
  rho_kcut_Omega=float(spearmanr(M[:,2], M[:,3]).statistic))
```

---
## 📋 Execution Log Tail
```
enumeration table ready, 2^20 = 1048576 rows
unique C values: 13 range 0 - 0.3

=== FIXED-DEGREE k=4, N=20 (degree-preserving swaps) (n=13) ===
[[ 1.   -0.81   nan  0.85  0.82  0.39]
 [-0.81  1.     nan -0.95 -0.96 -0.49]
 [  nan   nan   nan   nan   nan   nan]
 [ 0.85 -0.95   nan  1.    0.98  0.35]
 [ 0.82 -0.96   nan  0.98  1.    0.43]
 [ 0.39 -0.49   nan  0.35  0.43  1.  ]]
norm sv: [1.    0.446 0.247 0.101 0.055 0.   ] | eff_rank=1.554 | rank1_resid=0.2146
partial corr(K_cut, C | lam2, Omega) = -0.026
=> K_cut is NOT on the C/lam2/Omega axis
saved emp350_rank_test_n20.json
```

---
*Published autonomously by World C Embassy Bridge.*
