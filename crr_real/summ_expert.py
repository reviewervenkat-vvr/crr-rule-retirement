import json, sys, glob, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import summarize as S
for f in sorted(glob.glob("results_expert/expert_*.json")):
    res = json.load(open(f))
    print("\n##", res["tag"]); print("degraded", res["degraded"], "refB", res.get("refB_label"))
    print("val_n", res["val_n"]); print("sizes", res["sizes"])
    print("shareB*poolB n:", [round(s*res["sizes"]["poolB"]) for s in res["shareB"]])
    print(S.rules_table(res)); print(); print(S.d2a_table(res)); print(); print(S.d2b_table(res))
    d = res["D2a"]; R, nu = d["R"], d["nu"]; m = len(res["tau"])
    print("\nper-rule D2a: share of runs retired [pre-switch | post-switch], mean delay after switch (steps) for post retirements")
    for k in ("modeA","modeB","cs","binomB","ph","phT","adwin"):
        v = d["methods"][k]; ra = np.array(v["retired_at"])
        pre = (ra >= 0) & (ra < nu); post = ra >= nu
        row = []
        for j in range(m):
            dl = ra[post[:, j], j] - nu
            row.append(f"E{j}:{pre[:,j].mean():.2f}|{post[:,j].mean():.2f}" + (f"({np.median(dl):.0f})" if dl.size else ""))
        nf = sum(1 for x in v["log"] if x[3]=="false")
        print(f"{k:7s} false={nf} ", " ".join(row))
    d = res["D2b"]; R2, nu2 = d["R"], d["nu"]
    print("per-rule D2b share pre|post:")
    for k in ("modeA","modeB","cs","binomB","ph","phT","adwin"):
        ra = np.array(d["methods"][k]["retired_at"])
        print(f"{k:7s}", " ".join(f"E{j}:{((ra[:,j]>=0)&(ra[:,j]<nu2)).mean():.2f}|{(ra[:,j]>=nu2).mean():.2f}" for j in range(m)),
              "statuses:", {s: sum(x[3]==s for x in d['methods'][k]['log']) for s in ('justified','false','ambiguous')})
