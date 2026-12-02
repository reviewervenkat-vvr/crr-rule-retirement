import json, numpy as np, sys
sys.path.insert(0,'.'); import summarize as S
NAME = {"none":"No maintenance","modeA":"CRR Mode A","modeB":"CRR Mode B-F","cs":"Betting CS \\[10\\]",
        "binomB":"Binomial, Bonferroni","ph":"Page–Hinkley, default","phT":"Page–Hinkley\\*","adwin":"ADWIN (default)"}
CELL = {"coverage_CA2014_CA2018":"CA 2014 → CA 2018","coverage_CA2018_TX2018":"CA 2018 → TX 2018"}
R = {k: json.load(open(f"results_expert/expert_{k}.json")) for k in CELL}
def f3(x): return f"{x:.3f}"
def c(x): return f"{x:,.1f}"
out=[]
# rule table
out.append("**Table S22.1.** Expert rules: floor τ (validation split of file A), number of validation inputs routed to the rule, share of inputs and exact precision π in stream pools A and B, and the reference-split label after the switch used to grade D2b. Status: decays = at or above the floor in pool A and below it in pool B; healthy = at or above in both; weak = below in both.\n")
out.append("| Cell | Rule | τ | Validation n | Share A | π A | Share B | π B | Reference label B | Status |")
out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for k,res in R.items():
    for j,lab in enumerate(res["rule_labels"]):
        t,pa,pb=res["tau"][j],res["piA"][j],res["piB"][j]
        st = "healthy" if pa>=t and pb>=t else ("decays" if pa>=t else ("weak" if pb<t else "recovers"))
        out.append(f"| {CELL[k]} | E{j} {lab} | {f3(t)} | {res['val_n'][j]:,.0f} | {f3(res['shareA'][j])} | {f3(pa)} | {f3(res['shareB'][j])} | {f3(pb)} | {res['refB_label'][j]} | {st} |")
out.append("\n**Table S22.2.** D2a, resampled streams (100 replications of 100,000 steps; switch at step 50,000). False runs: share of runs with at least one false retirement (95% Clopper–Pearson interval). Retirements: justified / false. Before: retirements before the switch (all justified for CRR, since the weak rules were below their floors in pool A). EE: mean excess errors per run (95% bootstrap interval).\n")
out.append("| Cell | Method | False runs | Retirements | Before | EE |"); out.append("| --- | --- | --- | --- | --- | --- |")
for k,res in R.items():
    d=res["D2a"]; nu=d["nu"]; Rn=d["R"]
    for mth,v in d["methods"].items():
        log=v["log"]; fr={r for (r,j,t,s,fa) in log if s=="false"}
        nj=sum(x[3]=="justified" for x in log); nf=sum(x[3]=="false" for x in log); pre=sum(x[2]<nu for x in log)
        lo,hi=S.cp(len(fr),Rn); ee=np.array(v["EE"]); elo,ehi=S.boot(ee)
        out.append(f"| {CELL[k]} | {NAME[mth]} | {len(fr)/Rn:.3f} \\[{lo:.3f}, {hi:.3f}\\] | {nj} / {nf} | {pre} | {c(ee.mean())} \\[{c(elo)}, {c(ehi)}\\] |")
out.append("\n**Table S22.3.** D2a, share of the 100 runs in which each method retired each rule before / after the switch. Bold: rules that decay in the cell; italic: healthy controls, for which every retirement is false.\n")
hdr="| Cell | Method | "+" | ".join(f"E{j}" for j in range(8))+" |"
out.append(hdr); out.append("| --- | --- | "+" | ".join("---" for _ in range(8))+" |")
for k,res in R.items():
    d=res["D2a"]; nu=d["nu"]
    st=[]
    for j in range(8):
        t,pa,pb=res["tau"][j],res["piA"][j],res["piB"][j]
        st.append("d" if pa>=t and pb<t else ("h" if pa>=t and pb>=t else "w"))
    for mth,v in d["methods"].items():
        if mth=="none": continue
        ra=np.array(v["retired_at"]); cells=[]
        for j in range(8):
            s=f"{((ra[:,j]>=0)&(ra[:,j]<nu)).mean():.2f} / {(ra[:,j]>=nu).mean():.2f}"
            cells.append(f"**{s}**" if st[j]=="d" else (f"*{s}*" if st[j]=="h" else s))
        out.append(f"| {CELL[k]} | {NAME[mth]} | "+" | ".join(cells)+" |")
out.append("\n**Table S22.4.** D2a, median firings of a rule up to its retirement, in runs that retired it: from the start of the stream for retirements before the switch, from the switch for retirements after it. A dash: never retired in that period.\n")
out.append(hdr); out.append("| --- | --- | "+" | ".join("---" for _ in range(8))+" |")
for k,res in R.items():
    d=res["D2a"]; nu=d["nu"]
    for mth,v in d["methods"].items():
        if mth=="none": continue
        ra=np.array(v["retired_at"]); fi=np.array(v["fires"]); fa=np.array(v["fires_after"]); cells=[]
        for j in range(8):
            pre=(ra[:,j]>=0)&(ra[:,j]<nu); post=ra[:,j]>=nu
            a=f"{np.median(fi[pre,j]):,.0f}" if pre.any() else "–"; b=f"{np.median(fa[post,j]):,.0f}" if post.any() else "–"
            cells.append(f"{a} / {b}")
        out.append(f"| {CELL[k]} | {NAME[mth]} | "+" | ".join(cells)+" |")
out.append("\n**Table S22.5.** D2b, natural streams (20 random orders of pools A and B). Retirements graded against the reference split of file B: justified / false / ambiguous; orders with a retirement graded false.\n")
out.append("| Method | "+" | ".join(f"{CELL[k]}: graded | {CELL[k]}: false orders" for k in R)+" |")
out.append("| --- | --- | --- | --- | --- |")
for mth in R["coverage_CA2014_CA2018"]["D2b"]["methods"]:
    row=[]
    for k,res in R.items():
        log=res["D2b"]["methods"][mth]["log"]; cnt={s:sum(x[3]==s for x in log) for s in ("justified","false","ambiguous")}
        fo=len({x[0] for x in log if x[3]=="false"})
        row+= [f"{cnt['justified']} / {cnt['false']} / {cnt['ambiguous']}", f"{fo} of 20"]
    out.append(f"| {NAME[mth]} | "+" | ".join(row)+" |")
out.append("\n**Table S22.6.** D2b, share of the 20 orders in which CRR retired each rule before / after the switch.\n")
out.append(hdr); out.append("| --- | --- | "+" | ".join("---" for _ in range(8))+" |")
for k,res in R.items():
    d=res["D2b"]; nu=d["nu"]
    for mth in ("modeA","modeB"):
        ra=np.array(d["methods"][mth]["retired_at"])
        out.append(f"| {CELL[k]} | {NAME[mth]} | "+" | ".join(f"{((ra[:,j]>=0)&(ra[:,j]<nu)).mean():.2f} / {(ra[:,j]>=nu).mean():.2f}" for j in range(8))+" |")
open("s22_tables.md","w").write("\n".join(out)+"\n"); print("\n".join(out))
