"""Paired tests for the change-time mixture comparison (Supplement S19): Wilcoxon signed-rank, one Holm family."""
import json, glob
import numpy as np
from scipy.stats import wilcoxon
def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for i, k in enumerate(o):
        run = max(run, (m - i) * ps[k]); adj[k] = min(1, run)
    return adj
tests = []
def add(group, name, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    assert len(x) == len(y)
    d = x - y
    p = wilcoxon(x, y, zero_method="wilcox").pvalue if np.any(d != 0) else 1.0
    tests.append((group, name, x.mean(), y.mean(), int((d > 0).sum()), int((d < 0).sum()), p))
MIX = ("modeM", "modeMs")
# single rule (same seeds as the horizon study, S17; Mode B-F delays identical)
for nu in ("10000", "0"):
    s = json.load(open(f"results_mixture/ALT_m20_nu{nu}.json"))["methods"]
    dl = {k: np.array(s[k]["delays_all"]) for k in s}
    for n in ("2000", "5000"):
        dl[f"modeBR{n}"] = np.array(json.load(open(f"results_horizon/ALT_m20_n{n}_R_nu{nu}.json"))["methods"]["modeB"]["delays_all"])
    refs = ("modeB", "modeBR2000", "modeBR5000") if nu == "10000" else ("modeA", "modeBR2000", "modeBR5000")
    for ref in refs:
        for k in MIX:
            assert (dl[k] >= 0).all() and (dl[ref] >= 0).all()
            add(f"A single rule, nu={nu}", f"firings to retirement, {k} vs {ref}", dl[k], dl[ref])
# three rules
for nu in ("10000", "0"):
    q = json.load(open(glob.glob(f"results_mixture2/RQ4_nu{nu}_*")[0]))["methods"]
    nret = lambda k: sum((np.array(q[k]["delay"][j]) >= 0).astype(int) for j in ("0", "2", "6"))
    pairs = [(k, r) for r in ("modeB", "modeBR2000", "modeBR5000") for k in MIX]
    if nu == "10000":
        pairs += [("modeM_noR", "modeB_noR"), ("modeMs_noR", "modeB_noR")]
    pairs += [("modeB_noR", "modeB"), ("modeM_noR", "modeM"), ("modeMs_noR", "modeMs")]
    for k, ref in pairs:
        add(f"B three rules, nu={nu}", f"failing rules retired per run, {k} vs {ref}", nret(k), nret(ref))
        add(f"B three rules, nu={nu}", f"excess errors per run, {k} vs {ref}", q[k]["EE"], q[ref]["EE"])
# census coverage, temporal shift (D2a), ten-method run
c = json.load(open("results_mixture/census2/results_census_mix2/extra_coverage_CA2014_CA2018_mixture2.json"))
D = c["D2a"]; nu = D["nu"]; deg = set(c["degraded"]); R = D["R"]
def rec(k):
    v = np.zeros(R)
    for r, j, t, st, fa in D["methods"][k]["log"]:
        if j in deg and t >= nu: v[r] += 1
    return v / len(deg)
pairs = [(k, r) for r in ("modeB", "modeBR2000", "modeBR5000") for k in MIX]
pairs += [("modeM_noR", "modeB_noR"), ("modeMs_noR", "modeB_noR"), ("modeB_noR", "modeB"), ("modeM_noR", "modeM"), ("modeMs_noR", "modeMs")]
for k, ref in pairs:
    add("C census coverage", f"recall per run, {k} vs {ref}", rec(k), rec(ref))
    add("C census coverage", f"excess errors per run, {k} vs {ref}", D["methods"][k]["EE"], D["methods"][ref]["EE"])
adj = holm(np.array([t[6] for t in tests]))
print(f"Holm family: {len(tests)} tests")
print("| Scenario | Comparison | Mean, first | Mean, second | Runs first larger / smaller | p (Wilcoxon) | p (Holm) |")
print("| --- | --- | --- | --- | --- | --- | --- |")
for (g, n, a, b, gp, gm, p), pa in zip(tests, adj):
    print(f"| {g} | {n} | {a:.3f} | {b:.3f} | {gp} / {gm} | {p:.2g} | {pa:.2g} |")
