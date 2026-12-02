"""Summarise results_real/*.json into summary.md (tables to paste back) and Fig. 7.

Usage: python summarize.py [results_real]
"""
import glob, json, os, sys
import numpy as np
from scipy.stats import beta

NAME = {"none": "No maintenance", "modeA": "CRR Mode A", "modeB": "CRR Mode B-F", "cs": "Betting CS",
        "binomB": "Binomial, Bonferroni", "binomT": "Binomial, size-matched*", "ph": "Page–Hinkley, default",
        "phT": "Page–Hinkley, size-matched*", "adwin": "ADWIN (default)", "hddm": "HDDM-A (default)"}


def cp(k, n):
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return lo, hi


def boot(x, B=2000, seed=0):
    x = np.asarray(x, float); rng = np.random.default_rng(seed)
    if x.size < 2:
        return (float("nan"), float("nan"))
    mu = [x[rng.integers(0, x.size, x.size)].mean() for _ in range(B)]
    return tuple(np.percentile(mu, [2.5, 97.5]))


def d2a_table(res):
    d = res["D2a"]; R, nu = d["R"], d["nu"]; D = res["degraded"]
    L = ["| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |",
         "|---|---|---|---|---|---|---|"]
    for k, v in d["methods"].items():
        log = v["log"]
        fr = {r for (r, j, t, s, fa) in log if s == "false"}
        nj = sum(s == "justified" for *_, s, fa in log); nf = sum(s == "false" for *_, s, fa in log)
        pre = sum(t < nu for (r, j, t, s, fa) in log)
        lo, hi = cp(len(fr), R)
        ee = np.array(v["EE"]); elo, ehi = boot(ee)
        rec, rm = "—", "—"
        if D:
            jus = {(r, j) for (r, j, t, s, fa) in log if s == "justified" and t >= nu and j in D}
            rec = f"{len(jus) / (R * len(D)):.3f}"
            fa = np.array(v["fires_after"])[:, D]
            rm = " / ".join(f"{x:,.0f}" for x in fa.mean(0))
        L.append(f"| {NAME[k]} | {len(fr) / R:.3f} [{lo:.3f}, {hi:.3f}] | {nj} / {nf} | {pre} | {ee.mean():.1f} [{elo:.1f}, {ehi:.1f}] | {rec} | {rm} |")
    return "\n".join(L)


def d2b_table(res):
    d = res["D2b"]; R, nu = d["R"], d["nu"]
    L = ["| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |",
         "|---|---|---|---|---|---|"]
    lab = res.get("refB_label", [])
    for k, v in d["methods"].items():
        log = v["log"]
        fr = {r for (r, j, t, s, fa) in log if s == "false"}
        c = {s: sum(x[3] == s for x in log) for s in ("justified", "false", "ambiguous")}
        post = [lab[j] for (r, j, t, s, fa) in log if t >= nu] if lab else []
        pl = " / ".join(str(post.count(x)) for x in ("below", "above", "ambiguous"))
        lo, hi = cp(len(fr), R)
        L.append(f"| {NAME[k]} | {len(fr)}/{R} [{lo:.3f}, {hi:.3f}] | {c['justified']} | {c['false']} | {c['ambiguous']} | {pl} |")
    return "\n".join(L)


def rules_table(res):
    L = ["| Rule | Antecedent → class | Floor τ | Validation n | Share A | π pool A | Share B | π pool B | Ref. label B |",
         "|---|---|---|---|---|---|---|---|---|"]
    lab = res.get("refB_label", ["—"] * len(res["tau"]))
    for j, txt in enumerate(res["rules"][:-1]):
        L.append(f"| R{j} | {txt.split(': ', 1)[1]} | {res['tau'][j]:.3f} | {res['val_n'][j]:.0f} | {res['shareA'][j]:.3f} | "
                 f"{res['piA'][j]:.3f} | {res['shareB'][j]:.3f} | {res['piB'][j]:.3f} | {lab[j]} |")
    return "\n".join(L)


def stream_table(res):
    L = ["| Method | Retirements | Rules retired | First retirement (stream step) |", "|---|---|---|---|"]
    for k, v in res["methods"].items():
        if k == "none":
            continue
        log = v["log"]
        first = min((t for (r, j, t, s, fa) in log), default=None)
        L.append(f"| {NAME[k]} | {len(log)} | {', '.join('R%d' % j for (r, j, t, s, fa) in log) or '—'} | {first if first is not None else '—'} |")
    return "\n".join(L)


def fig7(res, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    tau, piA, piB = map(np.array, (res["tau"], res["piA"], res["piB"]))
    d = res["D2a"]; R, nu = d["R"], d["nu"]; m = len(tau)
    share = {}
    for k in ("modeA", "modeB"):
        cnt = np.zeros(m)
        for (r, j, t, s, fa) in d["methods"][k]["log"]:
            if t >= nu:
                cnt[j] += 1
        share[k] = cnt / R
    x = np.arange(m)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
    ax[0].scatter(x, piA, marker="o", s=22, color="#2a78d6", label="π, file A (before)", zorder=3)
    ax[0].scatter(x, piB, marker="s", s=22, color="#eb6834", label="π, file B (after)", zorder=3)
    ax[0].scatter(x, tau, marker="_", s=160, color="#1f2328", label="floor τ", zorder=2)
    ax[0].set_ylabel("Exact precision"); ax[0].legend(frameon=False, fontsize=8, ncol=3, loc="lower left")
    for j in res["degraded"]:
        ax[0].axvspan(j - 0.45, j + 0.45, color="#f9ece7", zorder=0)
    w = 0.38
    ax[1].bar(x - w / 2, share["modeA"], w, color="#2a78d6", label="CRR Mode A")
    ax[1].bar(x + w / 2, share["modeB"], w, color="#eb6834", label="CRR Mode B-F")
    ax[1].set_ylabel("Share of runs retired\nafter the switch"); ax[1].set_ylim(0, 1.02)
    ax[1].set_xticks(x, [f"R{j}" for j in x], fontsize=7); ax[1].legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(path + ".pdf"); fig.savefig(path + ".png", dpi=200)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "results_real"
    out = ["# CRR real-data results", "", "*Methods marked * use thresholds tuned on the synthetic N0 cell; they are not size-matched on these data.*", ""]
    for f in sorted(glob.glob(os.path.join(d, "folktables_*.json"))):
        res = json.load(open(f))
        out += [f"## Folktables {res['tag']}", "", f"Rule base ({len(res['tau'])} rules; SEX and RAC1P excluded). Degraded after the switch (exact, full rule base): {res['degraded']}", "",
                rules_table(res), "", f"### D2a, resampled stream (R = {res['D2a']['R']}, T = {res['D2a']['T']:,}, switch at {res['D2a']['nu']:,})", "", d2a_table(res), ""]
        if "D2b" in res:
            out += [f"### D2b, natural stream (R = {res['D2b']['R']} orders, T = {res['D2b']['T']:,}, switch at {res['D2b']['nu']:,})", "", d2b_table(res), ""]
        if "modeA" in res["D2a"]["methods"] and "modeB" in res["D2a"]["methods"]:
            fig7(res, os.path.join(d, f"fig7_{res['tag']}"))
    for f in sorted(glob.glob(os.path.join(d, "stream_*.json"))):
        res = json.load(open(f))
        out += [f"## Stream {res['tag']} (descriptive; {res['T']:,} monitored records, {len(res['tau'])} rules)", "", stream_table(res), ""]
    open(os.path.join(d, "summary.md"), "w").write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
