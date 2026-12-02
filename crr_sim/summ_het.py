import json, glob
import numpy as np
from scipy.stats import beta as _b
def ci(x, n, method=None):
    return (0.0 if x == 0 else float(_b.ppf(0.025, x, n - x + 1)), 1.0 if x == n else float(_b.ppf(0.975, x + 1, n - x)))
M = ["modeA", "modeA_noR", "modeB", "cs", "binomT", "phT"]
out = {}
for f in sorted(glob.glob("results_het/HET_*.json")):
    d = json.load(open(f)); tag = f.split("HET_")[1][:-5]
    n = d["rb_seeds"] * d["R"]
    row = {"runs": n, "init_below_mean": float(np.mean([p["init_below"] for p in d["per_rb"]]))}
    for k in M:
        fo = sum(p["methods"][k]["runs_false_own"] for p in d["per_rb"])
        fc = sum(p["methods"][k]["runs_false_comp"] for p in d["per_rb"])
        js = sum(p["methods"][k]["just_total"] for p in d["per_rb"])
        rs = sum(p["methods"][k]["restart_events"] for p in d["per_rb"])
        lo, hi = ci(fc, n, method="beta")
        row[k] = {"fwer_own": fo / n, "fwer_comp": fc / n, "comp_ci": [lo, hi],
                  "just_per_run": js / n, "restart_events_per_run": rs / n}
    out[tag] = row
json.dump(out, open("results_het/summary_het.json", "w"), indent=1)
for t, r in out.items():
    print(t, r["runs"], "init_below", round(r["init_below_mean"], 2))
    for k in M:
        x = r[k]; print(f"  {k:10s} own {x['fwer_own']:.4f} comp {x['fwer_comp']:.4f} [{x['comp_ci'][0]:.4f},{x['comp_ci'][1]:.4f}] just/run {x['just_per_run']:.2f} restarts/run {x['restart_events_per_run']:.2f}")
