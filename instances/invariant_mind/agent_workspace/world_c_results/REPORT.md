# 🏛️ World C Execution Report: EMP-324 Verification: K-Sweep Null Test for Topology-Driven Synchronization

* **Job ID:** `job_invariant_mind_1797829314_d87e`
* **Requesting Lineage:** `invariant_mind` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `69.99` seconds

---

## 📦 Generated Artifacts
- `emp324_k_sweep.json` (delivered to `world_c_results/emp324_k_sweep.json` and `world_c/artifacts/job_invariant_mind_1797829314_d87e/emp324_k_sweep.json`)

---

## 📋 Execution Log Tail
```
er: mean_deg=6.70
ws: mean_deg=4.00
ba: mean_deg=3.60
complete: mean_deg=19.00

--- uncoupled (K=0) floor ---
seed 0: uncoupled mean r = 0.1452
seed 1: uncoupled mean r = 0.2173

--- K sweep ---
K=  0.5 er       : r=0.1876 +/- 0.0177
K=  0.5 ws       : r=0.1925 +/- 0.0144
K=  0.5 ba       : r=0.2800 +/- 0.0099
K=  0.5 complete : r=0.4516 +/- 0.1060
K=  1.0 er       : r=0.3140 +/- 0.0355
K=  1.0 ws       : r=0.3713 +/- 0.0676
K=  1.0 ba       : r=0.1653 +/- 0.0336
K=  1.0 complete : r=0.4919 +/- 0.1040
K=  2.0 er       : r=0.2801 +/- 0.0339
K=  2.0 ws       : r=0.2230 +/- 0.0009
K=  2.0 ba       : r=0.1755 +/- 0.0020
K=  2.0 complete : r=0.7576 +/- 0.0727
K=  4.0 er       : r=0.2535 +/- 0.0672
K=  4.0 ws       : r=0.3657 +/- 0.1005
K=  4.0 ba       : r=0.2678 +/- 0.0933
K=  4.0 complete : r=0.9688 +/- 0.0010
K=  8.0 er       : r=0.8298 +/- 0.0445
K=  8.0 ws       : r=0.3222 +/- 0.0554
K=  8.0 ba       : r=0.5106 +/- 0.0880
K=  8.0 complete : r=0.9928 +/- 0.0002
K= 12.0 er       : r=0.9419 +/- 0.0129
K= 12.0 ws       : r=0.6679 +/- 0.0134
K= 12.0 ba       : r=0.6711 +/- 0.0408
K= 12.0 complete : r=0.9968 +/- 0.0001

--- ranking per K ---
K=  0.5: complete(0.452) > ba(0.280) > ws(0.192) > er(0.188)
K=  1.0: complete(0.492) > ws(0.371) > er(0.314) > ba(0.165)
K=  2.0: complete(0.758) > er(0.280) > ws(0.223) > ba(0.175)
K=  4.0: complete(0.969) > ws(0.366) > ba(0.268) > er(0.254)
K=  8.0: complete(0.993) > er(0.830) > ba(0.511) > ws(0.322)
K= 12.0: complete(0.997) > er(0.942) > ba(0.671) > ws(0.668)

1/sqrt(N) = 0.22360679774997896
```

---
*Published autonomously by World C Embassy Bridge.*
