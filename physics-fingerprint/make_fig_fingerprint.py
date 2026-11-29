"""Physics fingerprint of two VLA policies on LIBERO-Spatial (artifact-checked sweep, one property changed at a time).
pi0: n = 50 episodes per point; OpenVLA: n = 10 per point (thinned grid). Values as in fingerprint.csv."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
matplotlib.rcParams["pdf.fonttype"] = 42  # embed TrueType, not Type 3
_fam = "Arial" if any("Arial" in f.name for f in font_manager.fontManager.ttflist) else "Liberation Sans"
plt.rcParams.update({"font.family": _fam, "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6})
P = dict(c="#1F5F8B", ls="-", marker="o")
O = dict(c="#C8691C", ls="--", marker="s")
panels = [
    ("Centre-of-mass offset (cm)", ([0, 1, 2, 3, 4], [100, 96, 92, 62, 28]), ([0, 1, 3, 4], [80, 60, 30, 0]), None),
    ("Restitution", ([0, .3, .5, .7], [100, 90, 66, 0]), ([0, .3, .7], [80, 80, 0]), None),
    ("Mass (× nominal)", ([1, 2, 5, 10, 20], [100, 100, 90, 88, 84]), ([1, 2, 10, 20], [80, 80, 60, 70]), "log"),
    ("Friction (× nominal)", ([1, .5, .25, .1, .05], [100, 96, 98, 98, 98]), ([1, .5, .1, .05], [80, 80, 80, 50]), "loginv"),
]
fig, axs = plt.subplots(1, 4, figsize=(6.6, 1.85), sharey=True)
for ax, (t, p, o, sc) in zip(axs, panels):
    ax.plot(*p, lw=1.4, ms=3.2, label=r"$\pi_0$ (n = 50 per point)", **P)
    ax.plot(*o, lw=1.2, ms=3.0, label="OpenVLA (n = 10 per point)", **O)
    if sc:
        ax.set_xscale("log")
    if sc == "loginv":
        ax.invert_xaxis()
        ax.set_xticks([1, .3, .1, .05]); ax.set_xticklabels(["1", "0.3", "0.1", "0.05"])
    if sc == "log":
        ax.set_xticks([1, 2, 5, 10, 20]); ax.set_xticklabels(["1", "2", "5", "10", "20"])
    ax.minorticks_off()
    ax.set_title(t, fontsize=9, pad=3)
    ax.set_ylim(-4, 105); ax.set_yticks([0, 50, 100]); ax.grid(axis="y", lw=0.3, c="#cccccc")
axs[0].set_ylabel("Task success (%)")
fig.legend(*axs[0].get_legend_handles_labels(), frameon=False, fontsize=9, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.02))
fig.tight_layout(pad=0.3, w_pad=0.8, rect=(0, 0, 1, 0.86))
fig.savefig("fingerprint.png", dpi=220)
