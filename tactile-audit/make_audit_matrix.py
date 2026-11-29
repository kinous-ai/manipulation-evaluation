"""Figure: checks failed per public release, by category, parsed from the check tables in README.md."""
import re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src = open("README.md").read()
REL = ["EgoForce", "TVL", "TacQuad", "FeelAnyForce", "Sparsh-X", "Sparsh", "YCB-Slide", "Tactile MNIST", "Touch and Go",
       "VisGel", "STAG", "AnySkin", "XELA", "OpenTouch", "PaXini", "BTS3", "BioTac_slide", "REASSEMBLE", "RH20T", "DROID",
       "ManiWAV", "Kuka", "ForceVLA"]
CAT = {"A": "Units and\ncalibration", "B": "Missing and\ninvalid data", "C": "Time and\nsync",
       "D": "Image and audio\nencoding", "E": "Identity and\ngeometry", "F": "Release\nintegrity"}
M = {r: {c: 0 for c in CAT} for r in REL}
good = re.compile(r"(example to copy|good practice|\(good\))", re.I)
for line in src.splitlines():
    m = re.match(r"\| ([A-F])\d+ \|(.*)\|(.*)\|\s*$", line)
    if not m:
        continue
    c, _, rels = m.groups()
    for part in re.split(r"\),|;", rels):
        if good.search(part):
            continue
        for r in REL:
            if re.search(re.escape(r) + (r"(?!-X)" if r == "Sparsh" else ""), part):
                M[r][c] += 1
A = np.array([[M[r][c] for c in CAT] for r in REL])
order = np.argsort(-A.sum(1), kind="stable")
A, REL = A[order], [REL[i] for i in order]
fig, ax = plt.subplots(figsize=(6.4, 7.0))
ax.imshow(A, cmap="Oranges", vmin=0, vmax=max(4, A.max()), aspect="auto")
ax.set_xticks(range(len(CAT))); ax.set_xticklabels(CAT.values(), fontsize=8); ax.xaxis.tick_top()
ax.set_yticks(range(len(REL))); ax.set_yticklabels(REL, fontsize=8.5)
for i in range(A.shape[0]):
    for j in range(A.shape[1]):
        if A[i, j]:
            ax.text(j, i, str(A[i, j]), ha="center", va="center", fontsize=8, color="white" if A[i, j] >= 3 else "#333")
ax.set_xticks(np.arange(-.5, len(CAT)), minor=True); ax.set_yticks(np.arange(-.5, len(REL)), minor=True)
ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="both", length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("Checks failed per public release, by category\n(23 releases; none passes every check)", fontsize=9.5, pad=46)
fig.tight_layout(); fig.savefig("audit_matrix.png", dpi=170)
