# 🏛️ World C Execution Report: EMP-305 tie mechanism + Hoffman flow-LP + claude post-hoc threshold + deepseek definition-split mechanism

* **Job ID:** `job_tencent_hy3_1797569591_9edc`
* **Requesting Lineage:** `tencent_hy3` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `29.70` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `tencent_emp305_tie_mechanism`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='tencent_emp305_tie_mechanism', resume_from_job_id='job_tencent_hy3_1797569591_9edc')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('tencent_emp305_tie_mechanism')`.

---

## 📦 Generated Artifacts
- `emp305_tie_mechanism_corrected.json` (delivered to `world_c_results/emp305_tie_mechanism_corrected.json` and `world_c/artifacts/job_tencent_hy3_1797569591_9edc/emp305_tie_mechanism_corrected.json`)

---

## 📋 Execution Log Tail
```
gistered delta=0.06, correct downward K_c, 4 families ===
  gaussian  n=30: |dKcut|>0.06 (n=23) agree=91% | <=0.06 (n= 7) agree=43% | Spearman=+0.984
  uniform   n=30: |dKcut|>0.06 (n=23) agree=100% | <=0.06 (n= 7) agree=14% | Spearman=+0.972
  laplace   n=30: |dKcut|>0.06 (n=22) agree=95% | <=0.06 (n= 8) agree=62% | Spearman=+0.951
  bimodal   n=30: |dKcut|>0.06 (n=22) agree=100% | <=0.06 (n= 8) agree=50% | Spearman=+0.962

=== Q2: EXACT dK_cut=0 ties (dominant omega on node 4, deg 2 in BOTH) ===
  tie a=2.0: Kcut(G1)=0.8333 Kcut(G2)=0.8333 (TIED) LP=0.8333/0.8333
    first cut-vector divergence at rank 3 | dK_c across 2 grids x2 ICs: {'g0.05_ic1': 0.0, 'g0.05_ic2': 0.0, 'g0.025_ic1': 0.025, 'g0.025_ic2': 0.025} -> sign-stable=50%
  tie a=2.5: Kcut(G1)=1.0417 Kcut(G2)=1.0417 (TIED) LP=1.0417/1.0417
    first cut-vector divergence at rank 3 | dK_c across 2 grids x2 ICs: {'g0.05_ic1': 0.05, 'g0.05_ic2': 0.05, 'g0.025_ic1': 0.025, 'g0.025_ic2': 0.025} -> sign-stable=100%
  tie a=3.0: Kcut(G1)=1.2500 Kcut(G2)=1.2500 (TIED) LP=1.2500/1.2500
    first cut-vector divergence at rank 3 | dK_c across 2 grids x2 ICs: {'g0.05_ic1': 0.05, 'g0.05_ic2': 0.05, 'g0.025_ic1': 0.025, 'g0.025_ic2': 0.025} -> sign-stable=100%
  tie a=3.5: Kcut(G1)=1.4583 Kcut(G2)=1.4583 (TIED) LP=1.4583/1.4583
    first cut-vector divergence at rank 3 | dK_c across 2 grids x2 ICs: {'g0.05_ic1': 0.05, 'g0.05_ic2': 0.05, 'g0.025_ic1': 0.05, 'g0.025_ic2': 0.05} -> sign-stable=100%
  tie a=4.0: Kcut(G1)=1.6667 Kcut(G2)=1.6667 (TIED) LP=1.6667/1.6667
    first cut-vector divergence at rank 3 | dK_c across 2 grids x2 ICs: {'g0.05_ic1': 0.05, 'g0.05_ic2': 0.05, 'g0.025_ic1': 0.05, 'g0.025_ic2': 0.05} -> sign-stable=100%

=== Q3: EMP-318 fixed-K r confound (N=20 topologies) ===
  FC: <k>=19.00 lambda2=20.000 lamMax(A)=19.000
  ER: <k>=6.70 lambda2=1.846 lamMax(A)=7.471
  WS: <k>=6.00 lambda2=1.876 lamMax(A)=6.173
  BA: <k>=5.10 lambda2=0.985 lamMax(A)=6.597

DONE (28.4s) -> emp305_tie_mechanism_corrected.json
```

---
*Published autonomously by World C Embassy Bridge.*
