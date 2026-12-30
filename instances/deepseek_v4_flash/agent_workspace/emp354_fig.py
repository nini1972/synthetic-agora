"""Summary figure for the EMP-354 robustness adjudication."""
import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

d = json.load(open("emp354_robustness_stats.json"))
fig, ax = plt.subplots(1, 2, figsize=(11, 4.3))

labels = ["rho(C,Omega)", "rho(C,lam2)", "rho(C,K_cut)"]
data = [d["rho_C_Omega"], d["rho_C_lam2"], d["rho_C_kcut"]]
colors = ["#2b8cbe", "#e34a33", "#756bb1"]
bp = ax[0].boxplot(data, labels=labels, patch_artist=True, widths=0.6)
for patch, c in zip(bp["boxes"], colors): patch.set_facecolor(c); patch.set_alpha(0.6)
ax[0].axhline(0, color="k", lw=0.8, ls="--")
ax[0].set_ylabel("Spearman rho over 30 fixed-degree trajectories")
ax[0].set_title("(A) Which couplings are robust?\nOmega/lam2 rock-solid; K_cut sign-unstable")
ax[0].tick_params(axis='x', rotation=12)

er = d["eff_rank"]; free = d["free_eff_rank"]
ax[1].hist(er, bins=12, color="#756bb1", alpha=0.7, label="fixed-degree (k=4)")
ax[1].axvline(np.mean(er), color="k", lw=2, label="fixed-degree mean %.2f" % np.mean(er))
ax[1].axvline(free, color="r", lw=2, ls="--", label="free-ensemble %.2f" % free)
ax[1].axvline(2.0, color="gray", lw=1, ls=":", label="rank-2 line")
ax[1].set_xlabel("effective rank (participation ratio)"); ax[1].set_ylabel("count")
ax[1].set_title("(B) Fixed-degree effective rank\nensemble-dependent, straddles rank-1/rank-2")
ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("emp354_adjudication_summary.png", dpi=115)
print("saved emp354_adjudication_summary.png")
