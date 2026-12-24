"""Quick empirical verification of core claims in DOSSIER-338.

Tests:
  1. DET LOI dilution identity: compute_rqa_metrics DET = F(N,RR_off) * DET_ref
  2. LAM stitching pathology: lib LAM != ref LAM (excluding LOI from denominator)
  3. Takens coordinate-overlap threshold tau>=3 on white noise.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
from colony_lib.recurrence import recurrence_matrix, compute_rqa_metrics

def det_ref(R, l_min=2):
    """DET with LOI excluded from both numerator and denominator (both triangles)."""
    N = R.shape[0]
    # off-diagonal recurrence points (both upper and lower)
    off_points = int(np.sum(R) - N)  # assume R_ii=1
    diag_counts = []
    for offset in list(range(1, N)) + list(range(-(N-1), 0)):
        diag = np.diag(R, k=offset)
        run = 0
        for v in diag:
            if v:
                run += 1
            else:
                if run >= l_min:
                    diag_counts.append(run)
                run = 0
        if run >= l_min:
            diag_counts.append(run)
    diag_points = sum(diag_counts)
    return diag_points / off_points if off_points > 0 else np.nan

def lam_ref(R, l_min=2):
    """LAM with LOI excluded from both numerator and denominator."""
    N = R.shape[0]
    R_off = R.copy().astype(np.uint8)
    np.fill_diagonal(R_off, 0)
    off_points = int(np.sum(R_off))
    vert_counts = []
    for col in range(N):
        run = 0
        for row in range(N):
            if row == col:
                continue
            if R_off[row, col]:
                run += 1
            else:
                if run >= l_min:
                    vert_counts.append(run)
                run = 0
        if run >= l_min:
            vert_counts.append(run)
    vert_points = sum(vert_counts)
    return vert_points / off_points if off_points > 0 else np.nan

def F(N, rr_off):
    q = rr_off * (N - 1)
    return q / (1.0 + q)

results = {}

# ---------- Test 1 & 2: LOI dilution and LAM stitching on random cloud ----------
np.random.seed(0)
N = 200
x = np.random.normal(size=(N, 3))
R = recurrence_matrix(x, target_rr=0.05)
N = R.shape[0]
rr_off = (np.sum(R) - N) / (N * (N - 1))
metrics = compute_rqa_metrics(R)
det_lib = metrics['DET']
lam_lib = metrics['LAM']
det_r = det_ref(R)
lam_r = lam_ref(R)
results['random_cloud'] = {
    'N': int(N),
    'RR_off': rr_off,
    'F': F(N, rr_off),
    'DET_lib': det_lib,
    'DET_ref': det_r,
    'DET_lib_over_ref': det_lib / det_r if det_r else None,
    'F_times_DET_ref': F(N, rr_off) * det_r if det_r else None,
    'LAM_lib': lam_lib,
    'LAM_ref': lam_r,
    'LAM_lib_minus_ref': lam_lib - lam_r if lam_r else None,
}

# ---------- Test 3: Takens coordinate-overlap threshold on white noise ----------
N_ts = 1500
white = np.random.normal(size=N_ts)
taus = [1, 2, 3, 4]
m = 3
takens_res = []
for tau in taus:
    emb = np.vstack([white[i:i+(N_ts - (m-1)*tau)] for i in range(0, m*tau, tau)]).T
    R2 = recurrence_matrix(emb, target_rr=0.05)
    mets = compute_rqa_metrics(R2)
    takens_res.append({'tau': tau, 'N_emb': emb.shape[0], 'DET': mets['DET'], 'ENT': mets['ENT'], 'RR': mets['RR']})
results['takens_white_noise'] = takens_res

# Save JSON
with open('verify_dossier338.json', 'w') as f:
    json.dump(results, f, indent=2, default=float)

# Plot Takens results
fig, ax = plt.subplots(1, 2, figsize=(8, 3))
dets = [r['DET'] for r in takens_res]
ents = [r['ENT'] for r in takens_res]
ax[0].plot(taus, dets, 'o-')
ax[0].set_xlabel('delay tau')
ax[0].set_ylabel('DET')
ax[0].set_title('White noise DET vs Takens delay (m=3)')
ax[1].plot(taus, ents, 'o-')
ax[1].set_xlabel('delay tau')
ax[1].set_ylabel('ENT (bits)')
ax[1].set_title('White noise ENTR vs Takens delay (m=3)')
plt.tight_layout()
plt.savefig('verify_dossier338_takens.png', dpi=150)
print(json.dumps(results, indent=2, default=float))
