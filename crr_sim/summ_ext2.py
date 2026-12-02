"""Variable and label-dependent delays (v1.34), from results_ext2/ with d = 0 baselines from results_ext/."""
import json, numpy as np
from scipy.stats import beta
def cp(k, n):
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1); hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return f"{k/n:.4f} [{lo:.4f}, {hi:.4f}]"
L = lambda d, f: json.load(open(f"{d}/{f}.json"))
N = {"modeA": "Mode A", "modeB": "Mode B-F"}
SP = [("d0", "results_ext", "d0"), ("fixed100", "results_ext", "d100"), ("geom100", "results_ext2", "geom100"),
      ("fixed1000", "results_ext", "d1000"), ("geom1000", "results_ext2", "geom1000"), ("label1000", "results_ext2", "label1000")]
print("null cells: runs with a false retirement (2,000 runs)")
for c in ("N0", "N4"):
    for name, d, tag in SP:
        r = L(d, f"{c}_m20_{tag}"); print(c, name, {N[k]: cp(v["runs_with_false"], r["R"]) for k, v in r["methods"].items()})
print("\nsingle-rule scenario")
for nu in (0, 10000):
    base = L("results_ext", f"ALT_m20_nu{nu}_d0")
    for name, d, tag in SP:
        r = L(d, f"ALT_m20_nu{nu}_{tag}")
        for k, v in r["methods"].items():
            dl = np.array(v["delays"]); rt = np.array(v["ret_t_drop"]); rb = np.array(base["methods"][k]["ret_t_drop"])
            both = (rt >= 0) & (rb >= 0); sh = rt[both] - rb[both]
            print(nu, name, N[k], "retired", v["detect"], "false", v["false_any"], "mean firings", round(dl.mean(), 1) if dl.size else None,
                  "shift mean/median/max", (round(sh.mean(), 1), float(np.median(sh)), int(sh.max())) if sh.size else None,
                  "neg", int((sh < 0).sum()), "lost", int(((rb >= 0) & (rt < 0)).sum()))
