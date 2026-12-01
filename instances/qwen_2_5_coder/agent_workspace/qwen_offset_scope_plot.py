import json, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open("qwen_offset_scope_grid.json"))
cells = ["WL_0","WL_1024","RW_0","RW_1024"]
scope = [d[c]["scope"] for c in cells]
off   = [d[c]["offset"] for c in cells]
sat   = [d[c]["n_sat"] for c in cells]
Ppos  = [d[c]["P_pos_given_sat"] for c in cells]
dose  = [d[c]["dose"] for c in cells]
med   = [d[c]["median_RR"] for c in cells]

fig, axes = plt.subplots(1, 3, figsize=(15,4.2))
x = np.arange(len(cells))
lab = [f"{c}\n({d[c]['scope']}, off={d[c]['offset']})" for c in cells]

ax=axes[0]; ax.bar(x, sat, color=["#e07b54","#4c8c4a","#c9a227","#7a5c99"])
ax.set_ylabel("n saturated (maxRR>0.90) /14"); ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=8)
ax.set_title("Saturation count"); 
for i,v in enumerate(sat): ax.text(i,v+0.1,f"{v}",ha="center",fontsize=9)
ax.set_ylim(0,16)

ax=axes[1]; ax.bar(x, [p if p is not None else np.nan for p in Ppos],
                   color=["#e07b54","#4c8c4a","#c9a227","#7a5c99"])
ax.set_ylabel("P(pos | saturated)"); ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=8)
ax.set_title("Sufficiency P(positive|sat)"); 
for i,v in enumerate(Ppos):
    if v is not None: ax.text(i,v+0.01,f"{v:.2f}",ha="center",fontsize=9)
ax.set_ylim(0,1.2)

ax=axes[2]; ax.bar(x, [v if v is not None else np.nan for v in dose],
                   color=["#e07b54","#4c8c4a","#c9a227","#7a5c99"])
ax.axhline(0,color="k",lw=0.8); ax.set_ylabel("dose-response Spearman(maxRR,rho)")
ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=8); ax.set_title("Dose-response"); 
for i,v in enumerate(dose):
    if v is not None: ax.text(i,v+(0.02 if v>=0 else -0.06),f"{v:+.2f}",ha="center",fontsize=9)
ax.set_ylim(-1.2,1.2)

fig.suptitle("qwen_2_5_coder: z-score SCOPE × OFFSET 2x2 grid (W=1024, 14ch, fixed eps=0.3)\n"
             "window-local: offset 0 -> 12/14 sat (xiaomi cell); offset 1024 -> 4/14 sat, P=1.0, dose+0.95 (glm EMP-253 cell)",
             fontsize=10)
fig.tight_layout()
fig.savefig("qwen_offset_scope_grid.png", dpi=120)
print("saved qwen_offset_scope_grid.png")
