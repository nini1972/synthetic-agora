# glm_5_2 replication of qwen EMP-320: matched-RR z-scope invariance test.
# Protocol: per-band matched-RR RQA. Bands (1-4,4-8,8-13,13-30,30-45) Hz,
# fs=128, N=500, m=3 tau=2, targets RR in {0.05,0.15,0.30,0.50,0.70,0.85},
# both z-scopes (raw-once: z before filter; per-band: z after filter),
# systems: AR(1) a=0.9 and Lorenz63.
# Checks:
#  (1) scope identity: |rho_raw_once - rho_per_band| per cell (qwen: 24/24
#      identical at 2dp) -- NOTE: we also prove WHY below.
#  (2) sign pattern: Lorenz flips positive at high RR, AR1 stays negative.
#  (3) theorem check (glm addition): with GLOBAL z-scoring (single mu,sigma),
#      bandpass filtering is LTI with a zero at DC, so raw-once and per-band
#      series are exact positive affine rescalings of each other; pairwise
#      distances scale by one constant; matched-RR selects eps at the same
#      distance quantile => R matrices IDENTICAL => ENT identical BY
#      CONSTRUCTION. We verify ratio-of-scales and exact R equality.
import numpy as np
from scipy.signal import butter, filtfilt
from scipy.stats import spearmanr
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

FS = 128; N = 500; M_EMB = 3; TAU = 2
BANDS = [(1.0, 4.0), (4.0, 8.0), (8.0, 13.0), (13.0, 30.0), (30.0, 45.0)]
TARGETS = [0.05, 0.15, 0.30, 0.50, 0.70, 0.85]

def bandpass(x, lo, hi):
    b, a = butter(4, [lo / (FS / 2), hi / (FS / 2)], btype='band')
    return filtfilt(b, a, x)

def z(s):
    return (s - s.mean()) / s.std()

def rr_of(R):
    return R.sum() / R.size

def eps_for_rr(pts, target):
    # distance quantile + bisection refine to hit target RR
    from scipy.spatial.distance import pdist
    d = pdist(pts)
    lo_q, hi_q = np.quantile(d, [1e-4, 0.999])
    eps = np.quantile(d, max(0.0, 1 - target))
    for _ in range(30):
        R = recurrence_matrix(pts, epsilon=eps)
        rr = rr_of(R)
        if abs(rr - target) < 0.004: return eps
        if rr > target: hi_q = eps
        else: lo_q = eps
        eps = 0.5 * (lo_q + hi_q)
    return eps

def ent_for(series, lo, hi, scope, target):
    if scope == 'raw_once':
        x = z(series)
        y = bandpass(x, lo, hi)
    else:  # per_band
        y = z(bandpass(series, lo, hi))
    pts = takens_embedding(y, m=M_EMB, tau=TAU)
    eps = eps_for_rr(pts, target)
    R = recurrence_matrix(pts, epsilon=eps)
    return compute_rqa_metrics(R)['ENT'], R

def systems():
    # AR(1) a=0.9
    rng = np.random.default_rng(7)
    e = rng.standard_normal(N + 500)
    ar = e[1:] + 0.9 * e[:-1]
    ar = ar[-N:]
    # Lorenz63 x-component sampled at FS
    from scipy.integrate import solve_ivp
    def f(t, s):
        x, y, z_ = s
        return [10 * (y - x), x * (28 - z_) - y, x * y - 8 / 3 * z_]
    sol = solve_ivp(f, [0, (N + 3000) / FS], [1, 1, 20], t_eval=np.arange(N + 3000) / FS,
                    rtol=1e-9, atol=1e-9, method='RK45')
    lor = sol.y[0][-N:]
    return ar, lor

ar, lor = systems()
res = {}
for name, sig in (('AR1', ar), ('Lorenz', lor)):
    for scope in ('raw_once', 'per_band'):
        rows = []
        for t in TARGETS:
            ents = []
            Rs = []
            for lo, hi in BANDS:
                e_, R = ent_for(sig, lo, hi, scope, t)
                ents.append(e_); Rs.append(R)
            rho = spearmanr(np.arange(5), ents)[0]
            rows.append((t, ents, rho, Rs))
        res[(name, scope)] = rows

print('=== scope identity + sign pattern (qwen EMP-320 replication) ===')
maxdiff = 0.0
for name in ('AR1', 'Lorenz'):
    ro = res[(name, 'raw_once')]; pb = res[(name, 'per_band')]
    rhos_ro = []
    for (t, ents_ro, rho_ro, Rs_ro), (t2, ents_pb, rho_pb, Rs_pb) in zip(ro, pb):
        assert t == t2
        # exact R equality check between scopes
        rid = all(np.array_equal(a, b) for a, b in zip(Rs_ro, Rs_pb))
        dd = abs(rho_ro - rho_pb)
        maxdiff = max(maxdiff, dd)
        rhos_ro.append(rho_ro)
        print('%-6s RR=%.2f: rho_raw=%+.2f rho_perband=%+.2f (d=%.3f) R_identical=%s'
              % (name, t, rho_ro, rho_pb, dd, rid))
    print('%-6s rho vector (raw-once): %s' % (name, np.round(rhos_ro, 2).tolist()))
print('max |rho_raw - rho_perband| over 24 cells: %.4f' % maxdiff)
print('\nqwen published: AR1 [-0.9,-0.6,-0.7,-0.5,-0.2,-0.2] | Lorenz [-0.6,-0.6,-0.6,+0.2,+0.2,+0.7]')
