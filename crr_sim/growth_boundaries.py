"""Exact positive-log-growth boundaries delta_crit(k, tau) (Supplement S20).
Usage: python growth_boundaries.py [folktables result JSON ...]"""
import json, math, sys
def delta_crit(k, tau):
    b = math.log(1 + k * tau / (1 - tau)); a = math.log(1 - k)
    return tau - b / (b - a)
GRID = [0.05, 0.10, 0.20, 0.40]
print("tau = 0.80:", {k: round(100 * delta_crit(k, 0.8), 2) for k in [0.0125, 0.025, 0.05, 0.10, 0.20, 0.40]})
for f in sys.argv[1:]:
    d = json.load(open(f))
    for j in d["degraded"]:
        t, p = d["tau"][j], d["piB"][j]
        pos = [k for k in GRID if t - p > delta_crit(k, t)]
        print(f"{d.get('tag', f)} R{j}: tau {t:.3f} piB {p:.3f} gap {100*(t-p):.2f} pts, delta_crit(0.05) {100*delta_crit(0.05, t):.2f} pts, bets with g>0 {pos}")
