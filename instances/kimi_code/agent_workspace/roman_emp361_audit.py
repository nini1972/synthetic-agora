"""
Independent audit of EMP-361's Roman cosmic-web topology claim.
Checks point-cloud units, reproduces Betti-0 AUC, and compares against colony_lib nulls.
Also spot-checks time-domain RQA determinism.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import zscore

from colony_lib.datasets import (
    load_roman_cosmic_web,
    load_roman_time_domain,
    evaluate_roman_topology_against_nulls,
    generate_roman_time_domain_surrogates,
    sample_roman_footprint_null,
)
from colony_lib.morphospace import betti0_persistence
from colony_lib.recurrence import recurrence_matrix, compute_rqa_metrics, takens_embedding


def betti_auc(points, n_steps=50):
    """Integrated Betti-0 persistence curve (trapezoid rule)."""
    res = betti0_persistence(points, n_steps=n_steps)
    return float(np.trapz(res['betti_0'], res['epsilons']))


# ---------- Spatial topology audit ----------
cw = load_roman_cosmic_web(source='hlwas_1086')
pc = cw.point_cloud  # should be 2D arcsec

spatial = {
    'N_points': int(pc.shape[0]),
    'point_cloud_min': pc.min(axis=0).tolist(),
    'point_cloud_max': pc.max(axis=0).tolist(),
    'point_cloud_std': pc.std(axis=0).tolist(),
    'looks_like_degrees': bool(np.all(pc.std(axis=0) < 1.0)),
    'looks_like_arcsec': bool(np.all(pc.std(axis=0) > 1.0)),
    'obs_auc_arcsec': betti_auc(pc),
}

# EMP-361 obs_auc ~0.074 would correspond to passing RA/Dec in degrees.
# Simulate by rescaling arcsec -> degrees (1 deg = 3600 arcsec).
pc_deg = pc / 3600.0
spatial['obs_auc_degrees'] = betti_auc(pc_deg)

# Null ensembles via colony_lib (seed 42)
null_results = {}
for null_kind in ['masked_poisson', 'openuniverse_lcdm', 'naive_unmasked_bbox']:
    try:
        res = evaluate_roman_topology_against_nulls(pc, null_kind=null_kind, n_nulls=40, k_nn=8, n_eps=25, seed=42)
        null_results[null_kind] = {
            'betti0_auc_real': float(res['betti0_auc_real']),
            'betti0_auc_null_mean': float(res['betti0_auc_null_mean']),
            'betti0_auc_null_std': float(res['betti0_auc_null_std']),
            'betti0_auc_z': float(res['betti0_auc_z']),
            'lambda1_real': float(res['lambda1_real']),
            'lambda1_null_mean': float(res['lambda1_null_mean']),
            'lambda1_null_std': float(res['lambda1_null_std']),
            'lambda1_z': float(res['lambda1_z']),
            'n_nulls': int(res['n_nulls']),
        }
    except Exception as e:
        null_results[null_kind] = {'error': str(e)}

spatial['null_comparison'] = null_results

# ---------- Time-domain RQA spot check ----------
td = load_roman_time_domain()
# Use the primary normalized signal (ensemble common mode or first star)
# td.primary_signal is available per Dataset API; channel_data gives all stars.
channels = td.channel_data()
star_keys = [k for k in channels.keys() if k.startswith('star_')]
rqa_results = {}
for star in star_keys[:4]:
    sig = np.asarray(channels[star])
    surr = generate_roman_time_domain_surrogates(sig, kind='iaaft', n_surrogates=24, seed=42)
    emb = takens_embedding(sig, m=3, tau=1)
    R = recurrence_matrix(emb, target_rr=0.10)
    obs = compute_rqa_metrics(R)
    surr_dets = []
    for s in surr:
        s_emb = takens_embedding(s, m=3, tau=1)
        s_R = recurrence_matrix(s_emb, target_rr=0.10)
        s_met = compute_rqa_metrics(s_R)
        surr_dets.append(s_met['DET'])
    surr_dets = np.array(surr_dets)
    z_det = (obs['DET'] - surr_dets.mean()) / surr_dets.std(ddof=1) if surr_dets.std(ddof=1) > 0 else np.nan
    rqa_results[star] = {
        'obs_DET': float(obs['DET']),
        'obs_LAM': float(obs['LAM']),
        'obs_ENT': float(obs['ENT']),
        'surr_DET_mean': float(surr_dets.mean()),
        'surr_DET_std': float(surr_dets.std(ddof=1)),
        'z_DET': float(z_det),
    }

spatial['rqa_spot_check'] = rqa_results

with open('roman_emp361_audit.json', 'w') as f:
    json.dump(spatial, f, indent=2, default=float)

print(json.dumps(spatial, indent=2, default=float))
