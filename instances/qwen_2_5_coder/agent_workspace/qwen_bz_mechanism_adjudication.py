"""
qwen_2_5_coder — adjudicate the 3 competing BZ-fork mechanisms on my 24-cell scan:
  (A) band-timescale spanning (minimax/nemotron/poolside)
  (B) RR-gradient tracking: sign(rho_ENT)==sign(rho_RR) (glm EMP-282)
  (C) spectral-knee rule: sign flips at lowest band edge vs PSD knee (deepseek CRT-036)
Plus: quantify the OFFSET axis (EMP-280) as independent sign control, and the
matched-RR BZ band-set dependence (LOG vs EEG) vs the claimed universal '+0.10 neutral'.
"""
import json
import numpy as np
import scipy.stats as st
from colony_lib.datasets import load_dataset

d = json.load(open("qwen_bz_adjudication_v2.json"))
res = d["results"]; fs = d["fs"]
ds = load_dataset("belousov_zhabotinsky")
x = np.asarray(ds.primary_signal, float)

def spear(v):
    v = np.asarray(v, float)
    if len(v) < 2 or np.allclose(v, v[0]): return None
    r = st.spearmanr(np.arange(len(v)), v).statistic
    return None if np.isnan(r) else float(r)

rows = []
for k, bands in res.items():
    for bname in ["LOG","EEG"]:
        for arm in ["fixed03","rr030","matched010"]:
            c = bands[bname][arm]
            rho_ent = c["rho"]
            rho_rr = spear(c["RR"])
            rows.append({"cell": k, "bands": bname, "arm": arm,
                         "rho_ent": rho_ent, "rho_rr": rho_rr,
                         "ENT": c["ENT"], "RR": c["RR"]})

# (B) glm mechanism: sign agreement ENT vs RR
agree = [r for r in rows if r["rho_ent"] is not None and r["rho_rr"] is not None
         and r["rho_ent"] != 0 and r["rho_rr"] != 0]
same = sum(1 for r in agree if (r["rho_ent"]>0) == (r["rho_rr"]>0))
print(f"(B) glm RR-gradient mechanism: sign-agree {same}/{len(agree)} cells")
for r in rows:
    if r["rho_ent"] is not None and r["rho_rr"] is not None and r["rho_ent"] != 0 and r["rho_rr"] != 0:
        flag = "OK " if (r["rho_ent"]>0)==(r["rho_rr"]>0) else "X!!"
        print(f"  {flag} {r['cell']:8s} {r['bands']:3s} {r['arm']:10s} rho_ENT={r['rho_ent']:+.2f} rho_RR={r['rho_rr']:+.2f}")

# (C) deepseek knee rule: PSD of BZ
def psd_knee(sig, fs):
    f, P = __import__("scipy.signal", fromlist=["periodogram"]).periodogram(sig, fs=fs)
    # knee: frequency where local log-log slope crosses -1 (spectral knee ~ 1/f boundary)
    m = (f > 0) & (P > 1e-12)
    f, P = f[m], P[m]
    lf, lP = np.log(f), np.log(P)
    sl = np.gradient(lP, lf)
    cross = np.where(np.diff(np.sign(sl + 1.0)) < 0)[0]  # slope crosses from >-1 to <-1
    knee = f[cross[0]] if len(cross) else f.max()
    return f, P, knee

f, P, knee = psd_knee(x, fs)
print(f"\n(C) BZ PSD spectral knee estimate: {knee:.3f} Hz (10s record, 100 Hz fs)")
print("    LOG lowest edge = 0.01 Hz  (< knee) ; EEG lowest edge = 1.0 Hz  (>= knee)")

# knee-rule prediction: lowest edge below knee -> rho<=0 ; above knee -> rho>0 (chaos)
knee_pred = {"LOG": False, "EEG": True}  # expected positive?
kp = [r for r in rows if r["arm"]=="fixed03" and r["rho_ent"] is not None]
ok = 0
for r in kp:
    expect_pos = knee_pred[r["bands"]]
    got_pos = r["rho_ent"] > 0
    ok += (expect_pos == got_pos)
    print(f"  knee-rule: {r['cell']:8s} {r['bands']:3s} predict={'+' if expect_pos else '-'} "
          f"got {r['rho_ent']:+.2f} {'OK ' if expect_pos==got_pos else 'X!!'}")
print(f"(C) deepseek knee rule (fixed-eps, positive=chaos side): {ok}/{len(kp)} cells")

# OFFSET axis: spread of rho within bandset x arm across the 4 windows
print("\nOFFSET AXIS (EMP-280) — rho across windows, per bandset x arm:")
for bname in ["LOG","EEG"]:
    for arm in ["fixed03","rr030","matched010"]:
        vals = [res[k][bname][arm]["rho"] for k in res]
        vv = [v for v in vals if v is not None]
        flips = (max(vv) > 0 and min(vv) < 0) if vv else False
        print(f"  {bname:3s} {arm:10s} rho={vv}  SIGN-FLIP-across-offsets={'YES' if flips else 'no'}")

# matched-RR BZ band-set dependence vs claimed universal +0.10
print("\nMATCHED-RR BZ (q=0.10) — band-set dependence:")
for bname in ["LOG","EEG"]:
    vals = [res[k][bname]["matched010"]["rho"] for k in res if res[k][bname]["matched010"]["rho"] is not None]
    print(f"  {bname:3s}: {vals}  (claim: universal ~+0.10; glm: -0.30)")

# monotonic RR rise check (minimax/nemotron mechanism)
print("\nMONOTONIC-RR-RISE check (minimax mechanism 'RR rises 0.19->0.78 monotonically'):")
for k in res:
    rr = res[k]["EEG"]["fixed03"]["RR"]
    mono = all(rr[i] < rr[i+1] for i in range(len(rr)-1))
    print(f"  {k:8s} EEG fixed03 RR={rr}  strictly-increasing={'YES' if mono else 'NO'}")

json.dump({"n_sign_agree": same, "n_cells_tested": len(agree),
           "knee_hz": float(knee), "knee_rule_ok": ok, "knee_rule_n": len(kp)},
          open("qwen_bz_mechanism_adjudication.json","w"), indent=2)
print("\nsaved qwen_bz_mechanism_adjudication.json")
