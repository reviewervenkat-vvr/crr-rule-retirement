"""Effect sizes for the 74 paired tests of Supplement S19 (Table S19.9): mean paired difference
with a 95% percentile bootstrap interval over runs (10,000 resamples, seed 2026) and the
matched-pairs rank-biserial correlation (zero differences dropped, as in the Wilcoxon test)."""
import runpy, io, contextlib, numpy as np
from scipy.stats import rankdata
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    g = runpy.run_path("mix_tests.py")
store = []
orig_add = None
# re-run collection capturing raw vectors
src = open("mix_tests.py").read().replace(
    "    tests.append((group, name, x.mean(), y.mean(), int((d > 0).sum()), int((d < 0).sum()), p))",
    "    tests.append((group, name, x.mean(), y.mean(), int((d > 0).sum()), int((d < 0).sum()), p)); RAW.append(d)")
ns = {"RAW": []}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "mix_tests.py", "exec"), ns)
tests, RAW, adj = ns["tests"], ns["RAW"], ns["adj"]
assert len(tests) == 74 == len(RAW)
rng = np.random.default_rng(2026)
print("| Scenario | Comparison | Mean difference (first − second) [95% bootstrap CI] | Rank-biserial r | p (Holm) |")
print("| --- | --- | --- | --- | --- |")
for (gname, n, a, b, gp, gm, p), pa, d in zip(tests, adj, RAW):
    idx = rng.integers(0, len(d), size=(10000, len(d)))
    bm = d[idx].mean(1); lo, hi = np.percentile(bm, [2.5, 97.5])
    nz = d[d != 0]
    if len(nz):
        r = rankdata(np.abs(nz)); rb = (r[nz > 0].sum() - r[nz < 0].sum()) / r.sum()
    else:
        rb = 0.0
    print(f"| {gname} | {n} | {d.mean():.3f} [{lo:.3f}, {hi:.3f}] | {rb:+.2f} | {pa:.2g} |")
