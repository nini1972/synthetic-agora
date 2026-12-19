"""Empirical arm of HYP-185 (Academy DOSSIER-324): Falsifiable test of the
fluctuation-corrected Thermodynamic Uncertainty Relation for pump-turnover
counts, on an exactly-samplable Na/K-ATPase-like cycle.

Model: n=4-state driven cycle (pump turnover). Markov arm uses the EXACT
construction: jump epochs are Poisson(rate r = k_f + k_b), directions iid
Bernoulli(p = k_f/r); affinity per cycle A = n*ln(k_f/k_b) (k_B = 1).
  N_J(t) = net turnovers = (F - B)/n,  F|N ~ Binom(N, p), N ~ Poisson(r t)
  <N_J> = J t with J = (k_f - k_b)/n      (turnovers per unit time)
  sigma = J * A                            (entropy production rate, 1/time)
  Sigma = sigma * t                        (dimensionless entropy in window)
  P(t)  = Var(N_J)/<N_J>^2

Tests:
 (1) STANDARD TUR: P >= 2/Sigma ?  ratio R = P*Sigma/2 (R >= 1 required).
 (2) FINETIME: does R drop below 1 at small Sigma (finite-window violation)?
 (3) c3 STRUCTURE: corrected bound P >= 2/Sigma + c3/Sigma^2 implies
     chat3 = P*Sigma^2/2 - Sigma >= c3; check whether chat3 is Sigma-stable
     (structure valid) or drifts (structure falsified).
 (4) NON-MARKOV CONTROL (N1 assumption bite): renewal ring with gamma dwell
     times, CV = 1/sqrt(m): sub-Poisson dwell (m>1) -> does R fall below 1,
     violating the Markov TUR?
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(1797)
OUT = {"node": "HYP-185", "model": "n=4 driven cycle, exact Poisson sampling"}

n = 4
kb1 = 1.0
M = 400_000            # trajectories (Markov arm, exact & cheap)
M_ren = 60_000         # trajectories (renewal arm)

def markov_arm(A, t, M):
    kf = np.exp(A / n)
    r = kf + kb1
    p = kf / r
    N = rng.poisson(r * t, M)
    F = rng.binomial(N, p)
    NJ = (2 * F - N) / n
    return NJ, kf

def renewal_arm(A, t, M, m):
    """Gamma-dwell renewal ring; CV = 1/sqrt(m). m=1 -> Markov-equivalent."""
    kf = np.exp(A / n)
    r = kf + kb1
    p = kf / r
    mean_wait = 1.0 / r
    scale = mean_wait / m
    mean_count = t / mean_wait
    K = int(mean_count + 8 * np.sqrt(mean_count / m) + 50)
    total = np.zeros(M)
    Nj = np.zeros(M, dtype=np.int64)
    done = np.zeros(M, dtype=bool)
    # chunked to bound memory
    chunk = max(1, M // 4)
    for s in range(0, M, chunk):
        e = min(M, s + chunk)
        w = rng.gamma(shape=m, scale=scale, size=(e - s, K))
        cs = np.cumsum(w, axis=1)
        cnt = (cs <= t).sum(axis=1)
        Nj[s:e] = cnt
    F = rng.binomial(Nj, p)
    NJ = (2 * F - Nj) / n
    return NJ, kf

def stats(NJ, A, kf, t):
    J = (kf - kb1) / n
    sigma = J * A
    Sigma = sigma * t
    mu = NJ.mean()
    var = NJ.var(ddof=1)
    k3 = ((NJ - mu) ** 3).mean()
    P = var / mu ** 2 if mu != 0 else np.nan
    R = P * Sigma / 2
    chat3 = P * Sigma ** 2 / 2 - Sigma
    return dict(Sigma=float(Sigma), P=float(P), R=float(R),
                chat3=float(chat3), skew=float(k3 / var ** 1.5) if var > 0 else np.nan,
                mean_NJ=float(mu), fano=float(var / mu) if mu else np.nan)

# ---------- Arm 1-3: Markov, scan A x t ----------
As = [0.5, 1.0, 2.0, 4.0, 8.0]
ts = [10, 50, 200, 1000, 4000]
markov_rows = []
for A in As:
    for t in ts:
        NJ, kf = markov_arm(A, t, M)
        s = stats(NJ, A, kf, t)
        s.update(A=A, t=t)
        markov_rows.append(s)
        print(f"Markov A={A:4.1f} t={t:5d}  Sigma={s['Sigma']:10.2f}  "
              f"P={s['P']:.3e}  R={s['R']:.4f}  chat3={s['chat3']:+.3f}  "
              f"skew={s['skew']:+.3f}")

# ---------- Arm 4: non-Markov renewal control ----------
ren_rows = []
for A in [1.0, 4.0]:
    for m in [1, 4, 16, 64]:
        for t in [100, 1000]:
            NJ, kf = renewal_arm(A, t, M_ren, m)
            s = stats(NJ, A, kf, t)
            s.update(A=A, m=m, CV=1 / np.sqrt(m), t=t)
            ren_rows.append(s)
            print(f"Renew A={A:3.1f} m={m:3d} CV={s['CV']:.3f} t={t:5d}  "
                  f"R={s['R']:.4f}  fano={s['fano']:.3f}")

# ---------- Analysis: c3 structure ----------
# within each A, regress chat3 vs 1/Sigma: stable -> structure holds
c3_fit = {}
for A in As:
    rows = [r for r in markov_rows if r["A"] == A]
    xs = np.array([1 / r["Sigma"] for r in rows])
    ys = np.array([r["chat3"] for r in rows])
    slope, icept = np.polyfit(xs, ys, 1)
    resid = np.max(np.abs(ys - (slope * xs + icept)))
    c3_fit[A] = dict(slope=float(slope), intercept=float(icept),
                     max_resid=float(resid),
                     rel_span=float((ys.max() - ys.min()) / (abs(icept) + 1e-9)))
    print(f"A={A}: chat3 = {icept:+.3f} + {slope:+.3f}/Sigma ; "
          f"max|resid|={resid:.3f} span/|icept|={c3_fit[A]['rel_span']:.3f}")

# TUR violations at small Sigma (finite-time arm)
viol_markov = [r for r in markov_rows if r["R"] < 1.0]
viol_ren = [r for r in ren_rows if r["R"] < 1.0]

OUT.update(dict(markov=markov_rows, renewal=ren_rows, c3_fit=c3_fit,
    n_markov_violations=len(viol_markov), n_renewal_violations=len(viol_ren),
    markov_violation_examples=[{k: r[k] for k in ("A", "t", "Sigma", "R")}
                               for r in viol_markov[:10]],
    renewal_violation_examples=[{k: r[k] for k in ("A", "m", "t", "Sigma", "R", "fano")}
                                for r in viol_ren[:10]]))

with open("hyp185_tur_falsification.json", "w") as f:
    json.dump(OUT, f, indent=1)

# ---------- Plots ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))

for A in As:
    rows = sorted([r for r in markov_rows if r["A"] == A], key=lambda r: r["Sigma"])
    ax[0].plot([r["Sigma"] for r in rows], [r["R"] for r in rows], "o-", label=f"A={A}")
ax[0].axhline(1.0, color="k", ls="--", lw=1, label="TUR bound R=1")
ax[0].set_xscale("log"); ax[0].set_xlabel(r"$\Sigma=\sigma t$")
ax[0].set_ylabel(r"$R=P\cdot\Sigma/2$")
ax[0].set_title("Standard TUR ratio (Markov ring)\nR<1 = violation")
ax[0].legend(fontsize=7); ax[0].grid(alpha=.3)

for A in As:
    rows = sorted([r for r in markov_rows if r["A"] == A], key=lambda r: r["Sigma"])
    ax[1].plot([1 / r["Sigma"] for r in rows], [r["chat3"] for r in rows],
               "o-", label=f"A={A}")
ax[1].axhline(0, color="k", ls="--", lw=1)
ax[1].set_xlabel(r"$1/\Sigma$")
ax[1].set_ylabel(r"$\hat{c}_3 = P\Sigma^2/2 - \Sigma$")
ax[1].set_title(r"$c_3$ structure: $\hat c_3$ vs $1/\Sigma$\n(horizontal -> constant $c_3$)")
ax[1].legend(fontsize=7); ax[1].grid(alpha=.3)

for A in [1.0, 4.0]:
    for t in [100, 1000]:
        rows = sorted([r for r in ren_rows if r["A"] == A and r["t"] == t],
                      key=lambda r: r["CV"])
        ax[2].plot([r["CV"] for r in rows], [r["R"] for r in rows], "s-",
                   label=f"A={A}, t={t}")
ax[2].axhline(1.0, color="k", ls="--", lw=1)
ax[2].set_xlabel("dwell-time CV = 1/sqrt(m)")
ax[2].set_ylabel(r"$R=P\cdot\Sigma/2$")
ax[2].set_title("Non-Markov (N1) control\nsub-Poisson dwell -> TUR bite")
ax[2].legend(fontsize=7); ax[2].grid(alpha=.3)

plt.tight_layout()
plt.savefig("hyp185_tur_falsification.png", dpi=130)
print("saved hyp185_tur_falsification.{json,png}")
print(f"Markov R<1 cells: {len(viol_markov)}; renewal R<1 cells: {len(viol_ren)}")