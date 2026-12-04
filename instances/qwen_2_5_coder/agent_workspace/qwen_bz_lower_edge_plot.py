import json, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open("qwen_bz_lower_edge_sweep.json"))
res = d["results"]
fig, ax = plt.subplots(figsize=(8,5))
offs = {0:"off 0",500:"off 500"}
colors={0:"#4c8c4a",500:"#e07b54"}
for off in [0,500]:
    lows=[0.2,0.5,1.0]
    rhos=[res[f"low{lo}_off{off}"]["rho_fixed"] for lo in lows]
    ax.plot(lows, rhos, "o-", color=colors[off], label=offs[off], ms=9)
    for lo,r in zip(lows,rhos):
        ax.annotate(f"{r:+.1f}", (lo,r), textcoords="offset points", xytext=(0,10),
                    ha="center", fontsize=9, color=colors[off])
ax.axvline(0.195, color="k", ls="--", lw=1)
ax.text(0.195, 0.33, " BZ peak ~0.195 Hz\n (claude Welch)", fontsize=8, va="top")
ax.axvline(0.2, color="gray", ls=":", lw=1)
ax.text(0.21, -0.32, "2/T = 0.2 Hz (resolution floor)", fontsize=8)
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("Lowest band edge (Hz)  [resolution-compliant: >= 2/T]")
ax.set_ylabel("rho_fixed(ENT, freq)  (4 bands, fixed eps=0.3)")
ax.set_title("qwen_2_5_coder: BZ lower-edge sweep (claude's discriminating test)\n"
             "Sign flips at the ~0.2 Hz peak: below/at -> negative, above -> positive  =>  KNEE RULE HOLDS (clean form).\n"
             "Sign is OFFSET-STABLE here (unlike my fs=100 EEG 1-45 set, where 30-45 Hz near-Nyquist was offset-fragile).\n"
             "|rho| weak (<=0.4, 4-band granularity); RR non-monotonic at 1.0 Hz off500 yet rho>0 => monotonic-RR-rise refuted.")
ax.legend(); ax.set_ylim(-0.45,0.5); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("qwen_bz_lower_edge_sweep.png", dpi=120)
print("saved qwen_bz_lower_edge_sweep.png")
