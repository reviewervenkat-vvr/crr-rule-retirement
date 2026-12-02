"""Change-time mixture comparator on the census streams (Supplement S19). Based on run_census_extra.py.

Two extra census experiments for CRR (revision of Section 6.5 and Section 7.4).

Put this file in the crr_real folder, next to run_folktables.py. It reuses the existing
modules and the already downloaded ACS files in data/. Nothing existing is changed or overwritten.

Data, splits, rule base and validation floors are built exactly as in run_folktables.py
(same seed 2026, same order of random draws), so the rule bases equal the published ones.

Experiment 1, tight floors (--floor-mode poolA):
    tau_j = (exact precision of rule j in stream pool A, full rule base) - margin.
    With margin 0 every rule sits exactly at its floor before the switch.
    --stream null : all T steps are drawn from pool A, so the stream never shifts and a
                    retirement is false unless a retirement elsewhere moved traffic into the
                    rule and lowered its precision below the floor (Definition 1, path by path).
    --stream shift: the usual D2a stream (pool A, then pool B from step T/2).
    D2a only (D2b uses reference-split labels, which are mostly ambiguous at such floors).

Experiment 2, finer bet grid (--grid fine):
    lambda(1 - tau) in {0.0125, 0.025, 0.05, 0.10, 0.20, 0.40} instead of {0.05, 0.10, 0.20, 0.40},
    published validation floors, usual D2a and D2b streams.

Output: <out>/extra_<task>_<state><year>_<state><year>_<label>.json, same layout as
folktables_*.json plus a "config" entry.
"""
import argparse, json, os, time
import numpy as np
import run_folktables as rf
import crr_engine_mix as crr_engine
from rules import learn_rules, floors, membership, correctness, restart_mask, region_counts, describe, cp_interval
from crr_engine import Truth

GRIDS = {"current": [0.05, 0.10, 0.20, 0.40], "fine": [0.0125, 0.025, 0.05, 0.10, 0.20, 0.40]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", default="income", choices=sorted(rf.TASKS))
    ap.add_argument("--state", default="CA"); ap.add_argument("--train-year", default="2014")
    ap.add_argument("--test-state", default=None); ap.add_argument("--test-year", default="2018")
    ap.add_argument("--data-dir", default="data"); ap.add_argument("--out", default="results_census_mix")
    ap.add_argument("--m", type=int, default=15); ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--R", type=int, default=100); ap.add_argument("--T", type=int, default=100000)
    ap.add_argument("--R2b", type=int, default=20)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--methods", default="none,modeA,modeB")
    ap.add_argument("--floor-mode", default="val", choices=["val", "poolA"])
    ap.add_argument("--margin", type=float, default=0.0, help="poolA floors: tau = pi_A - margin")
    ap.add_argument("--stream", default="shift", choices=["shift", "null"])
    ap.add_argument("--grid", default="current", choices=sorted(GRIDS))
    ap.add_argument("--skip-d2b", action="store_true")
    ap.add_argument("--label", required=True, help="short name for the output file")
    ap.add_argument("--mock", action="store_true", help="pipeline test on synthetic data only")
    ap.add_argument("--force", action="store_true", help="rerun even if the output file exists")
    a = ap.parse_args()
    ts = a.test_state or a.state
    rf.set_task(a.task)
    crr_engine.GRID_K = np.array(GRIDS[a.grid])           # read by crr_engine.run at call time
    tag = ("mock" if a.mock else f"{a.state}{a.train_year}_{ts}{a.test_year}")
    tag = f"{a.task}_{tag}_{a.label}"
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"extra_{tag}.json")
    if os.path.exists(path) and not a.force:
        print(f"[{tag}] already done ({path}); skipping. Use --force to rerun.")
        return
    rng = np.random.default_rng(a.seed)
    t0 = time.time()
    if a.mock:
        mk = rf.mock_acs if a.task == "income" else rf.mock_generic
        XA, yA = mk(60000, 0, 1); XB, yB = mk(60000, 1, 2)
    else:
        XA, yA = rf.load_acs(a.state, a.train_year, a.data_dir, a.task)
        XB, yB = rf.load_acs(ts, a.test_year, a.data_dir, a.task)
    print(f"[{tag}] loaded A {XA.shape} B {XB.shape} in {time.time() - t0:.0f}s")
    trA, vaA, rfA, poA = rf.split(len(yA), [0.4, 0.2, 0.2, 0.2], rng)
    poB, rfB = rf.split(len(yB), [0.5, 0.5], rng)

    rb = learn_rules(XA[trA], yA[trA], rf.CAT, m_max=a.m, seed=a.seed)
    m = len(rb["cons"])
    tau_val, kv, nv = floors(rb, XA[vaA], yA[vaA])
    rmask = restart_mask(rb)
    M = [membership(rb, XA[poA]), membership(rb, XB[poB])]
    C = [correctness(rb, yA[poA]), correctness(rb, yB[poB])]
    full = np.ones(m, bool)
    kA, nA = region_counts(M[0], C[0], full); kB, nB = region_counts(M[1], C[1], full)
    piA, piB = kA / np.maximum(nA, 1), kB / np.maximum(nB, 1)
    if a.floor_mode == "val":
        tau = tau_val
    else:
        tau = np.clip(piA - a.margin, 0.01, 0.99)
        above = np.nonzero(tau > piA)[0]
        if above.size:
            print("WARNING: floors above pool-A precision after clipping for rules", above.tolist())
    degraded = np.nonzero((nB > 0) & (piB < tau))[0]
    print(f"[{tag}] {m} rules; grid {GRIDS[a.grid]}; floors {np.round(tau, 4).tolist()}")
    print(f"[{tag}] pool A precision {np.round(piA, 4).tolist()}")

    res = {"tag": tag, "mock": a.mock, "state": a.state, "train_year": a.train_year, "test_state": ts,
           "test_year": a.test_year, "task": a.task, "features": rf.FEATURES, "alpha": a.alpha,
           "config": {"floor_mode": a.floor_mode, "margin": a.margin, "stream": a.stream, "grid": GRIDS[a.grid],
                      "methods": a.methods, "R": a.R, "T": a.T, "R2b": a.R2b, "seed": a.seed},
           "rules": describe(rb, rf.FEATURES), "cons": rb["cons"].tolist(), "tau": tau.tolist(),
           "tau_val": tau_val.tolist(), "val_k": kv.tolist(), "val_n": nv.tolist(),
           "piA": piA.tolist(), "piB": piB.tolist(), "nA": nA.tolist(), "nB": nB.tolist(),
           "shareA": (nA / len(poA)).tolist(), "shareB": (nB / len(poB)).tolist(),
           "degraded": degraded.tolist() if a.stream == "shift" else [],
           "restart_sets": [np.nonzero(r)[0].tolist() for r in rmask],
           "sizes": {"train": len(trA), "val": len(vaA), "refA": len(rfA), "poolA": len(poA),
                     "poolB": len(poB), "refB": len(rfB)}}
    methods = a.methods.split(",")

    # ---------------- D2a (same draws as run_folktables.py) ----------------
    nu = a.T // 2
    idx = np.empty((a.R, a.T), np.int32)
    idx[:, :nu] = rng.integers(0, len(poA), (a.R, nu))
    idx[:, nu:] = rng.integers(0, len(poB), (a.R, a.T - nu))
    fid = np.where(np.arange(a.T) < nu, 0, 1)
    if a.stream == "null":        # second half also from pool A; drawn after the published draws
        idx[:, nu:] = np.random.default_rng(a.seed + 1).integers(0, len(poA), (a.R, a.T - nu))
        fid = np.zeros(a.T, int)
    truth = Truth(M, C, tau, "exact")
    t1 = time.time()
    res["D2a"] = {"R": a.R, "T": a.T, "nu": nu if a.stream == "shift" else a.T,
                  "methods": crr_engine.run(M, C, idx, fid, tau, rmask, a.alpha, truth=truth,
                                            change_at=nu if a.stream == "shift" else None, methods=methods)}
    print(f"[{tag}] D2a done in {time.time() - t1:.0f}s")

    # ---------------- D2b (same draws as run_folktables.py) ----------------
    if not a.skip_d2b and a.stream == "shift":
        nAa, nBb = len(poA), len(poB)
        T2 = nAa + nBb
        idx2 = np.empty((a.R2b, T2), np.int32)
        for r in range(a.R2b):
            idx2[r, :nAa] = rng.permutation(len(poA))[:nAa]
            idx2[r, nAa:] = rng.permutation(len(poB))[:nBb]
        fid2 = np.where(np.arange(T2) < nAa, 0, 1)
        TM = [membership(rb, XA[rfA]), membership(rb, XB[rfB])]
        TC = [correctness(rb, yA[rfA]), correctness(rb, yB[rfB])]
        truth2 = Truth(TM, TC, tau, "ci")
        kR, nR = region_counts(TM[1], TC[1], full)
        lo, hi = cp_interval(kR, nR)
        res["refB_label"] = ["below" if (n > 0 and h < t) else ("above" if l >= t else "ambiguous")
                             for l, h, t, n in zip(lo, hi, tau, nR)]
        t1 = time.time()
        res["D2b"] = {"R": a.R2b, "T": T2, "nu": nAa,
                      "methods": crr_engine.run(M, C, idx2, fid2, tau, rmask, a.alpha, truth=truth2,
                                                change_at=nAa, methods=methods)}
        print(f"[{tag}] D2b done in {time.time() - t1:.0f}s")
    json.dump(res, open(path, "w"))
    print(f"[{tag}] saved {path}, total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
