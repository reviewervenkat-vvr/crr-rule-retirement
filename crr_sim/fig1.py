"""Fig. 1: model-level accuracy hides a local rule failure (one simulated run).

Three crisp rules on x ~ U[0,1]: R1 x < 0.45, R2 0.45 <= x < 0.85, R3 x >= 0.85.
All precisions 0.90; R3 drops to 0.65 at step 4,000. Floors tau = 0.80.
Model-level detector: Page-Hinkley (River defaults) on the overall error stream.
Per-rule monitor: CRR Mode A on R3 (alpha = 0.05, m = 3, 4-point grid).
Writes fig1_motivation.pdf/.png and results_v3/fig1.json.
"""
import json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

T, NU, SEED = 12000, 4000, 7
TAU, ALPHA, M = 0.80, 0.05, 3
LAM = np.array([0.05, 0.10, 0.20, 0.40]) / (1 - TAU)
rng = np.random.default_rng(SEED)
x = rng.uniform(size=T)
J = np.where(x < 0.45, 0, np.where(x < 0.85, 1, 2))
pi = np.full((T, 3), 0.90); pi[NU:, 2] = 0.65
Z = (rng.uniform(size=T) < pi[np.arange(T), J]).astype(float)

# Page-Hinkley on overall error stream (River defaults)
d, thr, a, mn_inst = 0.005, 50.0, 0.9999, 30
n = 0; mean = 0.0; s = 0.0; smin = 0.0; ph_alarm = None
for t in range(T):
    e = 1 - Z[t]; n += 1; mean += (e - mean) / n
    s = a * s + (e - mean - d); smin = min(smin, s)
    if n >= mn_inst and s - smin > thr:
        ph_alarm = t; break

# Model-level certified monitor: Mode A on overall accuracy against the same floor (m = 1)
Wg = np.ones(4); glob_alarm = None
for t in range(T):
    Wg *= 1 + LAM * (TAU - Z[t])
    if Wg.mean() >= 1.0 / ALPHA:
        glob_alarm = t; break

# CRR Mode A on rule 3
W = np.ones(4); crr_alarm = None; fires_after = 0
thrA = 1.0 / (ALPHA / M * 6 / math.pi ** 2)
for t in range(T):
    if J[t] != 2:
        continue
    if t >= NU:
        fires_after += 1
    W *= 1 + LAM * (TAU - Z[t])
    if W.mean() >= thrA:
        crr_alarm = t; break

win = 500
def roll(v):
    c = np.cumsum(np.insert(v, 0, 0)); return (c[win:] - c[:-win]) / win
acc = roll(Z)
r3 = np.nonzero(J == 2)[0]; z3 = Z[r3]
w3 = 100
c3 = np.cumsum(np.insert(z3, 0, 0)); p3 = (c3[w3:] - c3[:-w3]) / w3; t3 = r3[w3 - 1:]
exact_overall = (pi * np.array([0.45, 0.40, 0.15])).sum(1)

BLUE, ORANGE, INK, MUTED = "#2a78d6", "#eb6834", "#1f2328", "#6b7280"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(2, 1, figsize=(6.6, 4.6), sharex=True, gridspec_kw={"height_ratios": [1, 1]})
ax[0].plot(np.arange(win - 1, T), acc, color=BLUE, lw=1.6, label="Overall accuracy (rolling 500)")
ax[0].plot(exact_overall, color=BLUE, lw=1, ls="--", label="Overall accuracy (exact)")
ax[0].axhline(TAU, color=MUTED, lw=0.8, ls=":")
ax[0].set_ylim(0.5, 1.0); ax[0].set_ylabel("Accuracy")
ax[0].set_title("a  Model-level view", loc="left", fontsize=9, color=INK)
ax[0].legend(frameon=False, loc="lower left", fontsize=8)
ax[1].plot(t3, p3, color=ORANGE, lw=1.6, label="Rule R3 precision (rolling 100 firings)")
ax[1].plot(pi[:, 2], color=ORANGE, lw=1, ls="--", label="Rule R3 precision (exact)")
ax[1].axhline(TAU, color=MUTED, lw=0.8, ls=":"); ax[1].text(T * 0.99, TAU + 0.01, "floor τ = 0.80", ha="right", fontsize=8, color=MUTED)
ax[1].set_ylim(0.25, 1.05); ax[1].set_ylabel("Precision"); ax[1].set_xlabel("Step")
ax[1].set_title("b  Rule-level view", loc="left", fontsize=9, color=INK)
for a_ in ax:
    a_.axvline(NU, color=INK, lw=0.8)
ax[0].text(NU + 80, 0.53, "R3 fails", fontsize=8, color=INK)
if crr_alarm is not None:
    ax[1].axvline(crr_alarm, color=ORANGE, lw=1.2, ls="-.")
    ax[1].text(crr_alarm + 80, 0.30, f"CRR Mode A retires R3 (step {crr_alarm:,})", fontsize=8, color=INK)
lbl = "Page–Hinkley on overall error: no alarm" if ph_alarm is None else f"Page–Hinkley alarm, rule unknown (step {ph_alarm:,})"
ax[0].text(T * 0.99, 0.97, lbl, ha="right", fontsize=8, color=INK)
g = "Mode A on overall accuracy vs 0.80: no alarm" if glob_alarm is None else f"Mode A on overall accuracy: alarm at {glob_alarm:,}"
ax[0].text(T * 0.99, 0.92, g, ha="right", fontsize=8, color=INK)
if ph_alarm is not None:
    ax[0].axvline(ph_alarm, color=BLUE, lw=1.2, ls="-.")
ax[1].legend(frameon=False, loc="lower left", fontsize=8, bbox_to_anchor=(0, -0.02))
fig.tight_layout()
fig.savefig("fig1_motivation.pdf"); fig.savefig("fig1_motivation.png", dpi=200)
json.dump({"T": T, "nu": NU, "seed": SEED, "ph_alarm": ph_alarm, "global_modeA_alarm": glob_alarm, "crr_alarm": crr_alarm,
           "crr_fires_after": fires_after, "overall_acc_before": float(exact_overall[0]),
           "overall_acc_after": float(exact_overall[-1])}, open("results_v3/fig1.json", "w"), indent=1)
print(glob_alarm, ph_alarm, crr_alarm, fires_after, exact_overall[0], exact_overall[-1])
