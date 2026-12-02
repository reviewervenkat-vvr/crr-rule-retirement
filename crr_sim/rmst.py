"""Restricted mean time to retirement (RMST) in the single-rule scenario (Supplement S7.5).
Firings of rule 0 from the change to retirement, truncated at H = 2,000 firings; runs without
a retirement by the end of the run count as H (every run has more than 2,000 post-change firings).
Paired bootstrap over runs (10,000 resamples, seed 2026) for differences."""
import json, numpy as np
H = 2000
rng = np.random.default_rng(2026)
names = {"modeA": "Mode A", "modeB": "Mode B-F", "modeM": "Mixture, primary", "modeMs": "Mixture, sensitivity"}
print("| Change | Method | Retired by H | RMST(H) [95% CI] | Difference from Mode B-F [95% CI] |")
print("| --- | --- | --- | --- | --- |")
for nu in (0, 10000):
    d = json.load(open(f"results_mixture/ALT_m20_nu{nu}.json"))
    D = {k: np.array(v["delays_all"], float) for k, v in d["methods"].items()}
    T = {k: np.where((x < 0) | (x > H), H, x) for k, x in D.items()}
    n = len(T["modeA"]); idx = rng.integers(0, n, size=(10000, n))
    for k in ("modeA", "modeB", "modeM", "modeMs"):
        t = T[k]; b = t[idx].mean(1); lo, hi = np.percentile(b, [2.5, 97.5])
        ret = int(((D[k] >= 0) & (D[k] <= H)).sum())
        if k == "modeB": diff = "—"
        else:
            dd = (t - T["modeB"])[idx].mean(1); dl, dh = np.percentile(dd, [2.5, 97.5])
            diff = f"{(t - T['modeB']).mean():.1f} [{dl:.1f}, {dh:.1f}]"
        print(f"| ν = {nu:,} | {names[k]} | {ret}/{n} | {t.mean():.1f} [{lo:.1f}, {hi:.1f}] | {diff} |")
