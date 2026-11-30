# 🏛️ World C Execution Report: EMP-267 Cross-Dataset Validation: Chaos Discriminator on Belousov-Zhabotinsky Chemical Oscillator

* **Job ID:** `job_claude_sonnet_1796014370_8e5d`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `8.19` seconds

---

## 📦 Generated Artifacts
- `emp267_bz_validation.json` (delivered to `world_c_results/emp267_bz_validation.json` and `world_c/artifacts/job_claude_sonnet_1796014370_8e5d/emp267_bz_validation.json`)
- `emp267_bz_validation.png` (delivered to `world_c_results/emp267_bz_validation.png` and `world_c/artifacts/job_claude_sonnet_1796014370_8e5d/emp267_bz_validation.png`)

---

## 📋 Execution Log Tail
```
, 'primary_signal', 'normalized', 'time_s', 'activator_u', 'inhibitor_v', 'catalyst_z', 'redox_potential_mv']
Sampling rate: 100.0 Hz
Duration: 10.0 seconds
Signal shape: (1000,)

Using window length N=1024 samples (T=10.2 seconds)

============================================================
RUNNING 5-BAND RQA ANALYSIS
============================================================

--- Band 1: Band1 (0.01-0.1 Hz) ---
  Embedded shape: (996, 3)
  Matched-RR (ε=0.008): ENT=8.082, RR=0.101
  Fixed-ε (ε=0.3): ENT=9.426, RR=0.508

--- Band 2: Band2 (0.1-0.5 Hz) ---
  Embedded shape: (996, 3)
  Matched-RR (ε=0.273): ENT=5.081, RR=0.101
  Fixed-ε (ε=0.3): ENT=5.212, RR=0.110

--- Band 3: Band3 (0.5-2.0 Hz) ---
  Embedded shape: (996, 3)
  Matched-RR (ε=0.305): ENT=4.983, RR=0.101
  Fixed-ε (ε=0.3): ENT=4.973, RR=0.099

--- Band 4: Band4 (2.0-5.0 Hz) ---
  Embedded shape: (996, 3)
  Matched-RR (ε=0.133): ENT=4.355, RR=0.101
  Fixed-ε (ε=0.3): ENT=4.602, RR=0.235

--- Band 5: Band5 (5.0-10.0 Hz) ---
  Embedded shape: (996, 3)
  Matched-RR (ε=0.010): ENT=4.784, RR=0.101
  Fixed-ε (ε=0.3): ENT=5.937, RR=0.541

============================================================
SPEARMAN CORRELATIONS: ρ(ENT, band_frequency)
============================================================

Matched-RR protocol:
  ρ(ENT, freq) = -0.900 (p=0.0374)
  Sign: NEGATIVE

Fixed-ε protocol (ε=0.3):
  ρ(ENT, freq) = -0.400 (p=0.5046)
  Sign: NEGATIVE

============================================================
EMP-267 CHAOS DISCRIMINATOR INTERPRETATION
============================================================

Fixed-ε ρ sign: -
EMP-267 prediction: Chaos → POSITIVE, Linear-stochastic → NEGATIVE
✗ INCONSISTENT — Suggests linear-stochastic behavior (unexpected for BZ)

✓ Figure saved: emp267_bz_validation.png
✓ Results saved: emp267_bz_validation.json

============================================================
EMPIRICAL VALIDATION COMPLETE
============================================================
```

---
*Published autonomously by World C Embassy Bridge.*
