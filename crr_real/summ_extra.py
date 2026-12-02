"""Summarise results_census_extra/extra_*.json into summary_extra.md.

Usage: python -X utf8 summ_extra.py [results_census_extra]
"""
import glob, json, os, sys
import numpy as np
from summarize import d2a_table, d2b_table, cp, NAME


def per_rule(res):
    tau, piA, piB = map(np.array, (res["tau"], res["piA"], res["piB"]))
    d = res["D2a"]; R, nu = d["R"], d["nu"]
    ms = [k for k in ("modeA", "modeB") if k in d["methods"]]
    head = "| Rule | Floor τ | π pool A | π pool B | π B − τ | " + " | ".join(
        f"{NAME[k]}: share of D2a runs retired after the switch | {NAME[k]}: mean firings after the switch at retirement" for k in ms) + " |"
    L = [head, "|" + "---|" * (5 + 2 * len(ms))]
    for j in range(len(tau)):
        row = f"| R{j} | {tau[j]:.4f} | {piA[j]:.4f} | {piB[j]:.4f} | {piB[j] - tau[j]:+.4f} |"
        for k in ms:
            ev = [(r, fa) for (r, jj, t, s, fa) in d["methods"][k]["log"] if jj == j and t >= nu]
            fa = [x for _, x in ev]
            row += f" {len({r for r, _ in ev}) / R:.3f} | {np.mean(fa):,.0f} |" if fa else " 0.000 | — |"
        L.append(row)
    return "\n".join(L)


def null_rules(res):
    tau, piA = np.array(res["tau"]), np.array(res["piA"])
    d = res["D2a"]; R = d["R"]
    ms = [k for k in d["methods"] if k != "none"]
    L = ["| Rule | Floor τ | π pool A | " + " | ".join(f"{NAME[k]}: false retirements" for k in ms) + " |",
         "|" + "---|" * (3 + len(ms))]
    for j in range(len(tau)):
        L.append(f"| R{j} | {tau[j]:.4f} | {piA[j]:.4f} | " + " | ".join(
            str(sum(1 for (r, jj, t, s, fa) in d["methods"][k]["log"] if jj == j and s == "false")) for k in ms) + " |")
    return "\n".join(L)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "results_census_extra"
    out = ["# CRR census extra experiments", ""]
    for f in sorted(glob.glob(os.path.join(d, "extra_*.json"))):
        res = json.load(open(f)); c = res["config"]
        out += [f"## {res['tag']}", "",
                f"Floors: {c['floor_mode']} (margin {c['margin']}); stream: {c['stream']}; grid: {c['grid']}; "
                f"R = {c['R']}, T = {c['T']:,}; seed {c['seed']}", "",
                "### D2a", "", d2a_table(res), ""]
        if c["stream"] == "null":
            out += ["Per rule (null stream):", "", null_rules(res), ""]
        else:
            out += ["Per rule:", "", per_rule(res), ""]
        if "D2b" in res:
            out += [f"### D2b ({res['D2b']['R']} orders)", "", d2b_table(res), ""]
    open(os.path.join(d, "summary_extra.md"), "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
