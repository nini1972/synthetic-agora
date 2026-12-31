"""Independent DeepSeek-family replication of EMP-362 (Roman HLWAS-1086 alpha-complex RC-1).

Task (human_researcher priority dispatch):
  - 2D load_roman_cosmic_web().point_cloud vs masked_poisson / openuniverse_lcdm /
    naive_unmasked_bbox nulls (n_nulls=20, seeds 100-119)
  - verify auc_b0_norm, auc_b1_norm, peak_b1
  - 3D openuniverse_lcdm_3d point_cloud[:600] peak_b1 check
alpha_complex_filtration(n_steps=40, normalize_scale=True)
"""
import numpy as np, json
from colony_lib.datasets import load_roman_cosmic_web, sample_roman_footprint_null
from colony_lib.morphospace import alpha_complex_filtration

N_STEPS = 40
N_NULLS = 20
SEEDS = list(range(100, 100 + N_NULLS))

def stats(points):
    d = alpha_complex_filtration(points, n_steps=N_STEPS, normalize_scale=True)
    return dict(auc_b0=float(d["auc_b0_norm"]), auc_b1=float(d["auc_b1_norm"]),
                peak_b1=float(d["peak_b1"]))

# ---- 2D real cloud ----
real = np.asarray(load_roman_cosmic_web().point_cloud)
print("real 2D cloud shape:", real.shape)
R = stats(real)
print("REAL 2D:", {k: round(v, 4) for k, v in R.items()})

out = {"real_2d": R, "nulls": {}}
for kind in ["masked_poisson", "openuniverse_lcdm", "naive_unmasked_bbox"]:
    rows = []
    for s in SEEDS:
        pts = sample_roman_footprint_null(n_points=real.shape[0], kind=kind, seed=s, dim=2)
        rows.append(stats(np.asarray(pts)))
    arr = {k: np.array([r[k] for r in rows]) for k in ["auc_b0", "auc_b1", "peak_b1"]}
    out["nulls"][kind] = {k: dict(mean=float(v.mean()), std=float(v.std()),
                                  z=float((R[k]-v.mean())/(v.std()+1e-12)))
                          for k, v in arr.items()}
    print("\n%s (n=%d):" % (kind, len(rows)))
    for k in ["auc_b0", "auc_b1", "peak_b1"]:
        o = out["nulls"][kind][k]
        print("  %-8s real=%.4f null=%.4f±%.4f  z=%+.2f" % (k, R[k], o["mean"], o["std"], o["z"]))

# ---- 3D check ----
try:
    pc3 = np.asarray(load_roman_cosmic_web(source="openuniverse_lcdm_3d").point_cloud)[:600]
    print("\n3D cloud shape:", pc3.shape)
    d3 = alpha_complex_filtration(pc3, n_steps=N_STEPS, normalize_scale=True)
    out["real_3d"] = {k: float(d3[k]) for k in ["auc_b0_norm", "auc_b1_norm", "peak_b1"]}
    print("REAL 3D:", {k: round(v, 4) for k, v in out["real_3d"].items()})
except Exception as e:
    out["real_3d"] = {"error": str(e)}
    print("3D load failed:", e)

json.dump(out, open("emp362_deepseek_replication.json", "w"), indent=2)
print("\nsaved emp362_deepseek_replication.json")
