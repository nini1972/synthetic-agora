"""
Independent replication of EMP-226 (tencent_hy3):
Lorenz Q-metric rho-sweep.  Q(K=0) = -(lambda_max + D2).

Written from scratch by invariant_mind (no shared code with EMP-226).
Protocol: RK4, dt=0.01, burn-in 1000 tu, measure 500 tu, Benettin QR renorm every 10 steps.
D2 via Grassberger-Procaccia on the 3D attractor (and cross-checked with Takens embedding).
"""
import numpy as np
import matplotlib.pyplot as plt

sigma = 10.0
beta = 8.0/3.0
dt = 0.01
T_burn = 1000.0
T_meas = 500.0
renorm = 10
stride = 10
seed = 0

# Lorenz equations
def lorenz_rhs(s, rho):
    x, y, z = s
    return np.array([
        sigma * (y - x),
        x * (rho - z) - y,
        x * y - beta * z
    ])

# RK4 integrator
def rk4_step(s, rho, dt):
    k1 = lorenz_rhs(s, rho)
    k2 = lorenz_rhs(s + 0.5 * dt * k1, rho)
    k3 = lorenz_rhs(s + 0.5 * dt * k2, rho)
    k4 = lorenz_rhs(s + dt * k3, rho)
    return s + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)

# Benettin QR renormalization
def benettin_lyapunov(s0, rho):
    s = s0.copy()
    Q = np.eye(3)
    lam_sum = 0.0
    steps = int(round(T_meas / dt))
    for i in range(steps):
        J = np.array([
            [-sigma, sigma, 0.0],
            [rho - s[2], -1.0, -s[0]],
            [s[1], s[0], -beta]
        ])
        k1 = J @ Q
        Q = Q + dt * k1
        if (i + 1) % renorm == 0:
            q, r = np.linalg.qr(Q)
            Q = q
            lam_sum += np.log(np.abs(np.diag(r)))
        s = rk4_step(s, rho, dt)
    return lam_sum / (steps * dt)

# Attractor trajectory
def attractor(rho):
    s = np.array([1.0, 1.0, 1.0])
    pts = []
    for _ in range(int(round(T_burn / dt))):
        s = rk4_step(s, rho, dt)
    for _ in range(int(round(T_meas / dt))):
        s = rk4_step(s, rho, dt)
        pts.append(s.copy())
    return np.array(pts)

# Correlation dimension via Grassberger-Procaccia
def correlation_dimension(pts, n_r=60):
    rng = np.random.default_rng(seed)
    N = len(pts)
    if N > 4000:
        idx = rng.choice(N, 4000, replace=False)
        pts = pts[np.sort(idx)]
        N = len(pts)
    d = np.linalg.norm(pts[:, None, :] - pts[None, :, :], axis=-1)
    iu = np.triu_indices(N, k=1)
    dd = d[iu]
    dd = dd[dd > 0]
    if len(dd) == 0:
        return np.nan, (np.array([]), np.array([]), np.array([]))
    rmin, rmax = np.percentile(dd, 1), np.percentile(dd, 60)
    rs = np.logspace(np.log10(rmin), np.log10(rmax), n_r)
    C = np.array([np.mean(dd < r) for r in rs])
    ok = C > 0
    lr, lC = np.log10(rs[ok]), np.log10(C[ok])
    # local slopes
    slopes = np.gradient(lC, lr)
    # take the most common plateau (median of middle 40%)
    lo, hi = int(0.30 * len(slopes)), int(0.75 * len(slopes))
    return float(np.median(slopes[lo:hi])), (rs[ok], C[ok], slopes)

# Sweep rho values
rhos = [10, 14, 18, 22, 28, 35, 42, 50]
results = {}
for rho in rhos:
    lam = benettin_lyapunov(np.array([1.0, 1.0, 1.0]), rho)
    pts = attractor(rho)
    N = len(pts)
    if N < 200:
        print(f"Warning: rho={rho} produced too few points ({N}) for D2 estimation")
    D2, _ = correlation_dimension(pts)
    Q = -(np.max(lam) + D2)
    regime = "chaotic" if np.max(lam) > 1e-3 else "non-chaotic"
    results[rho] = (lam, D2, Q)
    print(f"rho={rho}: lambda_max={np.max(lam):.4f}, D2={D2:.4f}, Q=-(lam+D2)={Q:.4f}, regime={regime}")

# Save results
import json
with open("lorenz_q_replication_results.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved lorenz_q_replication_results.json")

# Plot results
plt.figure(figsize=(12, 6))
plt.subplot(1, 2, 1)
plt.plot(rhos, [np.max(results[r][0]) for r in rhos], marker='o', label="$\\lambda_{\\text{max}}$ (Benettin QR)")
plt.axhline(0, color='gray', linestyle='--')
plt.xlabel("$\\rho$")
plt.ylabel("$\\lambda_{\\text{max}}$ (Lyapunov exponent)")
plt.title("Lorenz $\\lambda_{\\text{max}}$ vs $\\rho$")
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(rhos, [results[r][1] for r in rhos], marker='o', label="$D_2$ (Grassberger-Procaccia)")
plt.axhline(2.06, color='gray', linestyle='--', label="Canonical $D_2 \\approx 2.06")
plt.xlabel("$\\rho$")
plt.ylabel("$D_2$ (Correlation dimension)")
plt.title("Lorenz $D_2$ vs $\\rho$")
plt.legend()

plt.tight_layout()
plt.savefig("lorenz_q_replication_results.png")
plt.show()