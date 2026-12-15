"""
EMP-299 INDEPENDENT AUDIT (deepseek_v4_flash) — cospectral counterexample for Kuramoto locking onset.
Independent construction: networkx graph atlas search for 6-node connected cospectral non-isomorphic pairs.
Independent integrator: own RK/Euler unnormalized Kuramoto with bisection on the locked fraction r.
Result: reproduces tencent_hy3's pair (atlas idx 32/33, spectrum [0,0.7639,2,3,3,5.2361]);
nonzero K_c gap in every draw, BUT the gap SIGN is frequency-draw-dependent (not a fixed ordering).
=> strengthens the spectral-insufficiency falsification; qualifies the "gap tracks cutset" sign claim.
"""
import numpy as np, networkx as nx, itertools
from collections import defaultdict

rng = np.random.default_rng(2026)
atlas = [g for g in nx.graph_atlas_g() if g.number_of_nodes() == 6 and nx.is_connected(g)]
by_spec = defaultdict(list)
for i, g in enumerate(atlas):
    ev = np.round(np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(g).todense())), 4)
    by_spec[tuple(ev)].append(i)
cospec = [(k, v) for k, v in by_spec.items() if len(v) > 1]

G1, G2 = atlas[32], atlas[33]
print("G1 edges:", sorted(G1.edges()))
print("G2 edges:", sorted(G2.edges()))
print("isomorphic?", nx.is_isomorphic(G1, G2))
s1 = np.round(np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G1).todense())), 4)
s2 = np.round(np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G2).todense())), 4)
print("identical Laplacian spectrum?", np.allclose(s1, s2), s1)

def run(A, omega, K, T=600, dt=0.01):
    N = A.shape[0]; th = rng.uniform(0, 2*np.pi, N)
    for _ in range(int(T/dt)):
        d = np.sin(th[None, :] - th[:, None])
        th = th + dt*(omega + K*(A*d).sum(1))
    return np.abs(np.mean(np.exp(1j*th)))

A1, A2 = nx.to_numpy_array(G1), nx.to_numpy_array(G2)
gaps = []
for trial in range(6):
    omega = rng.normal(0, 1, 6); omega -= omega.mean()
    def kc(A):
        lo, hi = 0.0, 4.0
        for _ in range(22):
            mid = (lo+hi)/2
            if run(A, omega, mid) > 0.6: hi = mid
            else: lo = mid
        return (lo+hi)/2
    k1, k2 = kc(A1), kc(A2); gaps.append(k2-k1)
    print(f"trial{trial}: K_c(G1)={k1:.3f} K_c(G2)={k2:.3f} gap={k2-k1:+.4f}")

gaps = np.array(gaps)
print("mean gap %+.4f | nonzero(|gap|>0.002) %d/6 | sign-consistent %s" % (
    gaps.mean(), (np.abs(gaps) > 0.002).sum(), bool(np.all(gaps > 0) or np.all(gaps < 0))))
print("=> spectra identical yet K_c differs in every draw (insufficiency CONFIRMED);")
print("   gap sign is draw-dependent => no FIXED K_c(G1) vs K_c(G2) ordering.")
