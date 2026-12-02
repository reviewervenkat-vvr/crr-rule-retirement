"""Case study: CRR on an expert-written rule base (Supplement S22).

The rule base is NOT learned. It is written from published US eligibility criteria for public
health coverage (Medicaid, CHIP, pregnancy Medicaid, VA health care) and from the exclusion of most
non-citizens from federal Medicaid. It is evaluated on the folktables task ACSPublicCoverage
(people under 65 with personal income at most $30,000; label 1 = has public health coverage).
Disability, sex and race are not used in antecedents, as in the learned rule bases of the paper.

Everything else (splits, floors, streams, methods, seeds) is exactly as in run_folktables.py:
    A: 40% train (unused here) | 20% validation (floors) | 20% reference A | 20% pool A
    B: 50% pool B | 50% reference B
D2a: 100 resampled streams of 100,000 steps, switch at step 50,000.  D2b: 20 natural orders.

Usage (from the crr_real folder, with the virtual environment active):
  python run_expert_rules.py --state CA --train-year 2014 --test-year 2018 --out results_expert
  python run_expert_rules.py --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_expert
  python run_expert_rules.py --mock          # pipeline test without data
Output: <out>/expert_<tag>.json, in the same format as folktables_<tag>.json.
"""
import argparse, json, os, time
import numpy as np
import run_folktables as rf
from rules import floors, membership, correctness, restart_mask, region_counts, cp_interval
from crr_engine import run, Truth

# ACS PUMS codes used below:
#   ESR 1-2 civilian employed, 3 unemployed, 4-5 armed forces, 6 not in labor force
#   MIL 1 active duty now, 2 served on active duty in the past (veteran), 3 training only, 4 never served
#   CIT 5 not a U.S. citizen;  FER 1 gave birth in the past 12 months
#   PINCP personal income in dollars; $17,000 is about 138% of the federal poverty level for one adult
#   (the Medicaid-expansion limit), using the 2018 guideline of $12,140.
EXPERT_RULES = [
    # (label, [(feature, op, value), ...], class)
    ("Pregnancy Medicaid",            [("FER", "==", 1)], 1),
    ("Children's Medicaid and CHIP",  [("AGEP", "<=", 18)], 1),
    ("VA health care, low income",    [("MIL", "==", 2), ("PINCP", "<=", 17000)], 1),
    ("Non-citizen exclusion",         [("CIT", "==", 5)], 0),
    ("Expansion adult, not working",  [("ESR", "==", 6), ("PINCP", "<=", 17000)], 1),
    ("Expansion adult, unemployed",   [("ESR", "==", 3), ("PINCP", "<=", 17000)], 1),
    ("Expansion adult, working poor", [("ESR", ">", 0), ("ESR", "<=", 2), ("PINCP", "<=", 17000)], 1),
    ("Employed above the limit",      [("ESR", ">", 0), ("ESR", "<=", 2), ("PINCP", ">", 17000)], 0),
]
DEFAULT_CLASS = 0


def build_rule_base(features):
    d = len(features)
    lo = np.full((len(EXPERT_RULES), d), -np.inf); hi = np.full((len(EXPERT_RULES), d), np.inf)
    lits = []
    for j, (_, conds, _) in enumerate(EXPERT_RULES):
        L = []
        for f, op, v in conds:
            i = features.index(f)
            if op == "<=":
                hi[j, i] = min(hi[j, i], v)
            elif op == ">":
                lo[j, i] = max(lo[j, i], np.nextafter(v, np.inf))
            else:
                lo[j, i] = max(lo[j, i], v); hi[j, i] = min(hi[j, i], v)
            L.append((i, op, v))
        lits.append(L)
    return {"lo": lo, "hi": hi, "cons": np.array([c for _, _, c in EXPERT_RULES], int),
            "default": DEFAULT_CLASS, "literals": lits}


def describe(rb, names):
    out = []
    for j, (lab, _, _) in enumerate(EXPERT_RULES):
        txt = " AND ".join(f"{names[f]} {op} {t:g}" for f, op, t in rb["literals"][j])
        out.append(f"E{j}: IF {txt} THEN {rb['cons'][j]}   [{lab}]")
    out.append(f"DEFAULT: {rb['default']}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="CA"); ap.add_argument("--train-year", default="2014")
    ap.add_argument("--test-state", default=None); ap.add_argument("--test-year", default="2018")
    ap.add_argument("--data-dir", default="data"); ap.add_argument("--out", default="results_expert")
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--R", type=int, default=100); ap.add_argument("--T", type=int, default=100000)
    ap.add_argument("--R2b", type=int, default=20); ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--methods", default="none,modeA,modeB,cs,binomB,ph,phT,adwin")
    ap.add_argument("--mock", action="store_true"); ap.add_argument("--skip-d2b", action="store_true")
    a = ap.parse_args()
    rf.set_task("coverage")
    F = rf.FEATURES
    ts = a.test_state or a.state
    tag = "mock" if a.mock else f"coverage_{a.state}{a.train_year}_{ts}{a.test_year}"
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    t0 = time.time()
    if a.mock:
        XA, yA = rf.mock_generic(60000, 0, 1); XB, yB = rf.mock_generic(60000, 1, 2)
    else:
        XA, yA = rf.load_acs(a.state, a.train_year, a.data_dir, "coverage")
        XB, yB = rf.load_acs(ts, a.test_year, a.data_dir, "coverage")
    print(f"loaded A {XA.shape} B {XB.shape} in {time.time() - t0:.0f}s")
    trA, vaA, rfA, poA = rf.split(len(yA), [0.4, 0.2, 0.2, 0.2], rng)   # same splits as run_folktables.py
    poB, rfB = rf.split(len(yB), [0.5, 0.5], rng)

    rb = build_rule_base(F)
    m = len(rb["cons"])
    tau, kv, nv = floors(rb, XA[vaA], yA[vaA])
    rmask = restart_mask(rb)
    for line in describe(rb, F):
        print("  ", line)
    print("floors", np.round(tau, 3).tolist())
    M = [membership(rb, XA[poA]), membership(rb, XB[poB])]
    C = [correctness(rb, yA[poA]), correctness(rb, yB[poB])]
    full = np.ones(m, bool)
    kA, nA = region_counts(M[0], C[0], full); kB, nB = region_counts(M[1], C[1], full)
    piA, piB = kA / np.maximum(nA, 1), kB / np.maximum(nB, 1)
    degraded = np.nonzero((nB > 0) & (piB < tau))[0]
    print("exact precision pool A:", np.round(piA, 3).tolist())
    print("exact precision pool B:", np.round(piB, 3).tolist())
    print("below floor after the switch:", degraded.tolist())
    res = {"tag": tag, "rule_base": "expert", "mock": a.mock, "state": a.state, "train_year": a.train_year,
           "test_state": ts, "test_year": a.test_year, "task": "coverage", "features": F, "alpha": a.alpha,
           "rules": describe(rb, F), "rule_labels": [r[0] for r in EXPERT_RULES], "cons": rb["cons"].tolist(),
           "tau": tau.tolist(), "val_k": kv.tolist(), "val_n": nv.tolist(), "piA": piA.tolist(), "piB": piB.tolist(),
           "shareA": (nA / len(poA)).tolist(), "shareB": (nB / len(poB)).tolist(), "degraded": degraded.tolist(),
           "restart_sets": [np.nonzero(r)[0].tolist() for r in rmask],
           "sizes": {"val": len(vaA), "refA": len(rfA), "poolA": len(poA), "poolB": len(poB), "refB": len(rfB)}}
    methods = a.methods.split(",")
    nu = a.T // 2
    idx = np.empty((a.R, a.T), np.int32)
    idx[:, :nu] = rng.integers(0, len(poA), (a.R, nu)); idx[:, nu:] = rng.integers(0, len(poB), (a.R, a.T - nu))
    fid = np.where(np.arange(a.T) < nu, 0, 1)
    t1 = time.time()
    res["D2a"] = {"R": a.R, "T": a.T, "nu": nu, "methods": run(M, C, idx, fid, tau, rmask, a.alpha,
                  truth=Truth(M, C, tau, "exact"), change_at=nu, methods=methods)}
    print(f"D2a done in {time.time() - t1:.0f}s")
    if not a.skip_d2b:
        nAa, nBb = len(poA), len(poB); T2 = nAa + nBb
        idx2 = np.empty((a.R2b, T2), np.int32)
        for r in range(a.R2b):
            idx2[r, :nAa] = rng.permutation(nAa); idx2[r, nAa:] = rng.permutation(nBb)
        fid2 = np.where(np.arange(T2) < nAa, 0, 1)
        TM = [membership(rb, XA[rfA]), membership(rb, XB[rfB])]
        TC = [correctness(rb, yA[rfA]), correctness(rb, yB[rfB])]
        kR, nR = region_counts(TM[1], TC[1], full)
        lo, hi = cp_interval(kR, nR)
        res["refB_label"] = ["below" if (n > 0 and h < t) else ("above" if l >= t else "ambiguous")
                             for l, h, t, n in zip(lo, hi, tau, nR)]
        t1 = time.time()
        res["D2b"] = {"R": a.R2b, "T": T2, "nu": nAa, "methods": run(M, C, idx2, fid2, tau, rmask, a.alpha,
                      truth=Truth(TM, TC, tau, "ci"), change_at=nAa, methods=methods)}
        print(f"D2b done in {time.time() - t1:.0f}s")
    out = os.path.join(a.out, f"expert_{tag}.json")
    json.dump(res, open(out, "w"))
    print("saved", out, f"total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
