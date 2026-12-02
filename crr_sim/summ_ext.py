"""Summaries for Supplement S21 (delayed and selective labels), from results_ext/."""
import json, numpy as np
from scipy.stats import beta
def cp(k, n):
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1); hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return f"{k/n:.4f} [{lo:.4f}, {hi:.4f}]"
L = lambda f: json.load(open(f"results_ext/{f}.json"))
N = {"modeA": "Mode A", "modeB": "Mode B-F"}
print("Table S21.1 null cells, runs with a false retirement (2,000 runs)")
for c in ("N0", "N4"):
    for d in (0, 100, 1000):
        r = L(f"{c}_m20_d{d}"); R = r["R"]
        print(c, d, {N[k]: cp(v["runs_with_false"], R) for k, v in r["methods"].items()})
print("\nTable S21.2 single-rule scenario")
for nu in (0, 10000):
    base = L(f"ALT_m20_nu{nu}_d0")
    for d in (0, 100, 1000):
        r = L(f"ALT_m20_nu{nu}_d{d}")
        for k, v in r["methods"].items():
            dl = np.array(v["delays"]); rt = np.array(v["ret_t_drop"]); rb = np.array(base["methods"][k]["ret_t_drop"])
            both = (rt >= 0) & (rb >= 0)
            shift = np.unique(rt[both] - rb[both])
            print(nu, d, N[k], "retired", v["detect"], "false", v["false_any"], "mean firings", round(dl.mean(), 1) if dl.size else None,
                  "shift vs d=0", shift.tolist()[:5], "lost", int(((rb >= 0) & (rt < 0)).sum()))
print("\nTable S21.3 SPLIT cell (precision about 0.82 in every region; any retirement is false)")
for tag in ("all", "audit0.1", "audit0.5", "biased"):
    r = L(f"SPLIT_m20_{tag}"); R = r["R"]
    print(tag, {N[k]: (cp(v["runs_with_false"], R), v["rule_retirements"]) for k, v in r["methods"].items()})
print("\nTable S21.4 audit rate; declining rule 0 at 0.70 from the start (500 runs, 40,000 steps)")
for q in ("1", "0.5", "0.25", "0.1", "0.05"):
    r = L(f"ALT_m20_nu0_q{q}")
    for k, v in r["methods"].items():
        dl = np.array(v["delays"]); rt = np.array(v["ret_t_drop"]); rt = rt[rt >= 0]
        print(q, N[k], "retired", v["detect"], "false runs", v["false_any"], "median firings", float(np.median(dl)) if dl.size else None,
              "median steps", float(np.median(rt)) if rt.size else None)
