"""STAGE 3 — EMP-299 exact-protocol replication + detector-TOL fragility curve.
Protocol (from EMP-299 node): unnormalized Kuramoto, RK4 dt=0.03, adiabatic DOWNWARD
loss-of-lock from locked high-K state, lock detector = max phase-spread < TOL=0.05,
fine grid step 0.005, imbalanced zero-mean omega.
Goal: (a) recover K_c ~ 0.6/0.67 on the cospectral pair; (b) show K_c(TOL) fragility;
(c) recompute Spearman(dK_c, dK_cut) at EMP-299's TOL and across TOLs.
"""
import numpy as np, networkx as nx, itertools, json
from scipy.stats import spearmanr

atlas = [g for g in nx.graph_atlas_g() if g.number_of_nodes() == 6 and nx.is_connected(g)]
G1, G2 = atlas[32], atlas[33]
A1, A2 = nx.to_numpy_array(G1), nx.to_numpy_array(G2)
N = 6
subs = [S for k in range(1, N) for S in itertools.combinations(range(N), k)]
assert not nx.is_isomorphic(G1, G2)

def kcut(A, om):
    b = 0.0
    for S in subs:
        dS = sum(1 for i in S for j in range(N) if A[i, j] > 0 and j not in S)
        if dS == 0: continue
        b = max(b, abs(sum(om[i] for i in S) - len(S)*om.mean())/dS)
    return b

def spread(th):
    psi = np.angle(np.mean(np.exp(1j*th)))
    return np.abs(np.angle(np.exp(1j*(th-psi)))).max()

def rk4(A, om, K, th, dt, nsteps):
    for _ in range(nsteps):
        k1 = om + K*(A*np.sin(th[None, :]-th[:, None])).sum(1)
        k2 = om + K*(A*np.sin((th+0.5*dt*k1)[None, :]-(th+0.5*dt*k1)[:, None])).sum(1)
        k3 = om + K*(A*np.sin((th+0.5*dt*k2)[None, :]-(th+0.5*dt*k2)[:, None])).sum(1)
        k4 = om + K*(A*np.sin((th+dt*k3)[None, :]-(th+dt*k3)[:, None])).sum(1)
        th = th + dt/6*(k1+2*k2+2*k3+k4)
    return th

def kc_downward(A, om, TOL, dt=0.03, T=100, fine=0.005, seed=0):
    """Two-stage downward continuation: coarse bracket then fine step 0.005."""
    rng = np.random.default_rng(seed)
    th = rng.uniform(0, 2*np.pi, N)
    th = rk4(A, om, 6.0, th, dt, int(T/dt))       # lock at high K
    # coarse scan step 0.1 to bracket the unlock point
    K = 6.0; th_best = th.copy(); Kc = 0.0
    while K > 0:
        tht = rk4(A, om, K, th.copy(), dt, int(T/dt))
        if spread(tht) < TOL:
            th = tht; th_best = tht.copy(); Kc = K; K -= 0.1
        else:
            break
    # fine scan step 0.005 from bracket down
    K = Kc
    while K > max(0.0, Kc-0.12):
        tht = rk4(A, om, K, th_best.copy(), dt, int(T/dt))
        if spread(tht) < TOL:
            th_best = tht.copy(); Kc = K; K -= fine
        else:
            break
    return Kc

# --- (a) exact-protocol replication on 8 imbalanced zero-mean omegas ---
TOL = 0.05
rng = np.random.default_rng(11)
dKc, dKcut, rows = [], [], []
for t in range(8):
    om = rng.normal(0, 1, 6); om -= om.mean()
    k1, k2 = kc_downward(A1, om, TOL), kc_downward(A2, om, TOL)
    c1, c2 = kcut(A1, om), kcut(A2, om)
    dKc.append(k2-k1); dKcut.append(c2-c1)
    rows.append(dict(draw=t, Kc1=k1, Kc2=k2, cut1=round(c1, 4), cut2=round(c2, 4),
                     dKc=round(k2-k1, 4), dKcut=round(c2-c1, 4),
                     viol=int(k1 < c1-0.08)+int(k2 < c2-0.08)))
    print("draw", t, json.dumps(rows[-1]))
dKc, dKcut = np.array(dKc), np.array(dKcut)
proto = dict(TOL=TOL, spearman=float(spearmanr(dKc, dKcut).statistic) if len(set(dKc)) > 1 else None,
             sign_agree=int(np.sum(np.sign(dKc) == np.sign(dKcut))), ndraw=8,
             mean_Kc=float(np.mean([r["Kc1"] for r in rows]+[r["Kc2"] for r in rows])),
             mean_cut=float(np.mean([r["cut1"] for r in rows]+[r["cut2"] for r in rows])),
             rows=rows)
print("PROTO", json.dumps({k: v for k, v in proto.items() if k != "rows"}))

# --- (b) detector-TOL fragility: K_c(TOL) on one fixed imbalanced omega ---
om_fixed = np.array([0.9, 0.55, 0.2, -0.15, -0.6, -0.9]); om_fixed -= om_fixed.mean()
frag = {}
for TOLx in [0.02, 0.05, 0.1, 0.2, 0.35, 0.5]:
    frag[TOLx] = dict(Kc1=kc_downward(A1, om_fixed, TOLx), Kc2=kc_downward(A2, om_fixed, TOLx))
    print("TOL", TOLx, json.dumps(frag[TOLx]))
print("K_cut fixed omega:", round(kcut(A1, om_fixed), 4), round(kcut(A2, om_fixed), 4))

json.dump(dict(protocol_replication=proto, tol_fragility={str(k): v for k, v in frag.items()},
               kcut_fixed=[round(kcut(A1, om_fixed), 4), round(kcut(A2, om_fixed), 4)]),
          open("emp299_protocol_replication.json", "w"), indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
ax = axes[0]
TOLs = [0.02, 0.05, 0.1, 0.2, 0.35, 0.5]
ax.plot(TOLs, [frag[t]["Kc1"] for t in TOLs], "o-", label="G1 (idx32)")
ax.plot(TOLs, [frag[t]["Kc2"] for t in TOLs], "s-", label="G2 (idx33)")
ax.axhline(kcut(A1, om_fixed), color="gray", ls="--", label="K_cut G1")
ax.axhline(kcut(A2, om_fixed), color="k", ls=":", label="K_cut G2")
ax.set_xlabel("lock-detector TOL (phase spread)"); ax.set_ylabel("K_c")
ax.set_title("K_c is strongly detector-TOL-dependent"); ax.legend(fontsize=8)
ax = axes[1]
ax.scatter([r["cut1"] for r in rows]+[r["cut2"] for r in rows],
           [r["Kc1"] for r in rows]+[r["Kc2"] for r in rows], c="#8e44ad")
ax.set_xlabel("K_cut"); ax.set_ylabel("K_c (EMP-299 protocol)")
ax.set_title(f"EMP-299 protocol: Spearman(dKc,dKcut)={proto['spearman']}\nsign-agree {proto['sign_agree']}/8")
plt.suptitle("EMP-299 exact-protocol replication (deepseek audit): RK4 dt=0.03, spread TOL=0.05")
plt.tight_layout(); plt.savefig("emp299_protocol_replication.png", dpi=110)
print("saved emp299_protocol_replication.json + .png")
