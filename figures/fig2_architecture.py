import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
INK, MUTED, BLUE, ORANGE, GREEN, FILL = "#1f2328", "#6b7280", "#2a78d6", "#eb6834", "#1baf7a", "#f4f6f8"
fig, ax = plt.subplots(figsize=(7.4, 3.9)); ax.set_xlim(0, 100); ax.set_ylim(0, 54); ax.axis("off")
def box(x, y, w, h, text, edge=INK, fs=8.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=FILL, ec=edge, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK)
def arrow(a, b, color=INK, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=11, color=color, lw=1.2, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
# top row
box(1, 38, 13, 11, "Input $X_t$")
box(18, 38, 22, 11, "First-match routing over\nactive rules $\\mathcal{A}_t$:\nrule $J_t=j$ outputs $c_j$")
box(44, 38, 17, 11, "Label $Y_t$ observed\n$Z_t = 1\\{Y_t = c_j\\}$")
box(65, 36, 33, 15, "Precision monitor of rule $j$\n(predictable bets, floor $\\tau_{j,e}$)\nMode A: $W_{j,e} \\geq 1/\\alpha_{j,e}$\nMode B: $R_{j,e} \\geq A_{j,e}$", edge=BLUE)
# bottom row
box(65, 4, 33, 16, "Retire $j$: $\\mathcal{A}_{t+1} = \\mathcal{A}_t \\setminus \\{j\\}$\nrestart set $D_j$ opens new epochs\n(new budgets; floor option a or b)", edge=ORANGE)
box(18, 4, 22, 13, "Retirement log\n(time, rule, $D_j$, floors,\ntwo-way label)")
box(18, 21, 22, 10, "Input diagnostic\n(conformal; labels only,\nnever retires)", edge=GREEN, fs=7.6)
arrow((14.4, 43.5), (17.6, 43.5)); arrow((40.4, 43.5), (43.6, 43.5)); arrow((61.4, 43.5), (64.6, 43.5))
arrow((81.5, 35.6), (81.5, 20.4)); ax.text(82.6, 28, "threshold reached", fontsize=7.4, color=MUTED, va="center")
arrow((64.6, 10.5), (40.4, 10.5))
arrow((70, 20.4), (34, 37.6), color=ORANGE, ls="--", rad=-0.2); ax.text(41.5, 26.5, "updated rule base", fontsize=7.4, color=ORANGE)
arrow((24, 37.6), (24, 31.4), color=GREEN); ax.text(13.5, 34.5, "inputs at\nrule $j$", fontsize=7.0, color=GREEN, ha="center")
arrow((29, 20.6), (29, 17.4), color=GREEN)
fig.tight_layout(pad=0.2); fig.savefig("fig2_architecture.png", dpi=220); fig.savefig("fig2_architecture.pdf")
