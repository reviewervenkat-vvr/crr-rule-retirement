"""Fig. 6: Empirical curves of firings to retirement for degraded rule 0 (RQ4 scenario)."""
import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
COL = {"modeA": "#2a78d6", "modeB": "#eb6834", "cs": "#1baf7a", "binomT": "#eda100", "phT": "#e87ba4"}
LS = {"modeA": "-", "modeB": "--", "cs": "-.", "binomT": ":", "phT": (0, (5, 1, 1, 1))}
NAME = {"modeA": "CRR Mode A", "modeB": "CRR Mode B-F", "cs": "Betting CS", "binomT": "Binomial, size-matched", "phT": "Page–Hinkley, size-matched"}
def km(delay, fires):
    # empirical share of runs in which the rule is still active after x firings;
    # runs never retired stay in the numerator up to the step horizon (no extrapolation)
    d = np.asarray(delay); R = len(d); det = np.sort(d[d >= 0])
    xs = np.concatenate([[0], det, [max(np.max(fires), det.max() if det.size else 0)]])
    ys = np.concatenate([[1.0], 1 - np.arange(1, det.size + 1) / R, [1 - det.size / R]])
    return xs, ys
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
summ = {}
for a, nu, ttl in [(ax[0], 0, "a  Failure from the start (ν = 0)"), (ax[1], 10000, "b  Failure after 10,000 healthy steps")]:
    d = json.load(open(f"results_v3/RQ4_nu{nu}_a0.05_k0.4.json"))
    summ[nu] = {}
    for k in COL:
        v = d["methods"][k]; x, y = km(v["delay"]["0"], v["fires_after"]["0"])
        a.step(x, y, where="post", color=COL[k], ls=LS[k], lw=1.6, label=NAME[k])
        summ[nu][k] = float(y[-1])
    a.set_title(ttl, loc="left", fontsize=9); a.set_xlabel("Firings of rule 0 after the change")
    a.set_xlim(0, 2500 if nu == 0 else 2400)
ax[0].set_ylabel("Share of runs with rule 0 still active"); ax[0].set_ylim(0, 1.02)
ax[1].legend(frameon=False, fontsize=7.5, loc="upper right")
fig.tight_layout(); fig.savefig("fig6_survival.pdf"); fig.savefig("fig6_survival.png", dpi=200)
json.dump(summ, open("results_v3/fig6_final_survival.json", "w"), indent=1); print(summ)
