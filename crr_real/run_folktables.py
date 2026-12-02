"""Folktables experiments for CRR (Table 3 rows D2a and D2b).

Task: ACSIncome (income > $50k) from the American Community Survey PUMS via `folktables`.
Protected attributes SEX and RAC1P are excluded from rule antecedents.

File A = (state, train-year), file B = (test-state, test-year). Random disjoint splits:
    A: 40% train (rule learning) | 20% validation (floors) | 20% reference A | 20% pool A
    B: 50% pool B | 50% reference B
D2a  resampled stream: R replications; steps t < nu draw records with replacement from pool A,
     steps t >= nu from pool B. Each rule's conditional precision for this stream is exact
     (the empirical precision of its first-match region in the current pool).
D2b  natural stream: R random orders; all of pool A, then all of pool B, each record once.
     Reference precision from the disjoint reference splits, with Clopper-Pearson intervals:
     a rule is below floor (upper < tau), at or above (lower >= tau) or ambiguous.

Usage:
  python run_folktables.py --state CA --train-year 2014 --test-year 2018            # real data
  python run_folktables.py --mock                                                    # pipeline test
Outputs: <out>/folktables_<tag>.json  (rule base, floors, truth, per-method logs)
"""
import argparse, json, os, time
import numpy as np
from rules import learn_rules, floors, membership, correctness, restart_mask, region_counts, describe
from crr_engine import run, Truth, METHODS

# Rule-antecedent features per folktables task. Sex, race and disability indicators
# (SEX, RAC1P, DIS, DEAR, DEYE, DREM) are never used in antecedents; ST is constant per file.
TASKS = {
    "income": {"cls": "ACSIncome",
               "features": ["AGEP", "COW", "SCHL", "MAR", "OCCP", "POBP", "RELP", "WKHP"],
               "cat": ["COW", "MAR", "RELP"]},
    "coverage": {"cls": "ACSPublicCoverage",   # public health coverage, adults < 65, income < $30k
               "features": ["AGEP", "SCHL", "MAR", "ESP", "CIT", "MIG", "MIL", "ANC", "NATIVITY",
                            "PINCP", "ESR", "FER"],
               "cat": ["MAR", "ESP", "CIT", "MIG", "MIL", "ANC", "NATIVITY", "ESR", "FER"]},
}
EXCLUDED = ["SEX", "RAC1P", "DIS", "DEAR", "DEYE", "DREM", "ST"]
FEATURES = TASKS["income"]["features"]
CAT = np.array([f in TASKS["income"]["cat"] for f in FEATURES])


def set_task(name):
    global FEATURES, CAT
    FEATURES = TASKS[name]["features"]
    CAT = np.array([f in TASKS[name]["cat"] for f in FEATURES])


def load_acs(state, year, data_dir, task="income"):
    import folktables
    from folktables import ACSDataSource
    ACSIncome = getattr(folktables, TASKS[task]["cls"])     # the task object (name kept for brevity)
    ds = ACSDataSource(survey_year=str(year), horizon="1-Year", survey="person", root_dir=data_dir)
    acs = ds.get_data(states=[state], download=True)
    try:
        feats, label, _ = ACSIncome.df_to_pandas(acs)
        X = feats[FEATURES].to_numpy(dtype=float)
        y = label.to_numpy().ravel().astype(int)
    except AttributeError:                      # older folktables: numpy interface only
        Xall, y, _ = ACSIncome.df_to_numpy(acs)
        cols = list(ACSIncome.features)
        X = Xall[:, [cols.index(f) for f in FEATURES]].astype(float)
        y = np.asarray(y).astype(int)
    return X, y


def mock_acs(n, shift, seed):
    """Synthetic stand-in with the same columns, for testing the pipeline only."""
    rng = np.random.default_rng(seed)
    age = rng.integers(17, 80, n); cow = rng.integers(1, 9, n); schl = rng.integers(1, 25, n)
    mar = rng.integers(1, 6, n); occp = rng.integers(10, 9800, n); pobp = rng.integers(1, 555, n)
    relp = rng.integers(0, 18, n); wkhp = np.clip(rng.normal(40 + 3 * shift, 12, n), 1, 99).round()
    z = -6 + 0.04 * age + 0.22 * schl + 0.05 * wkhp - 0.3 * (mar != 1) + 0.0001 * occp
    if shift:   # concept change: young graduates now earn more, part-timers less
        z = z + 2.0 * ((schl >= 21) & (age < 35)) - 1.5 * (wkhp < 30)
    y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    X = np.column_stack([age, cow, schl, mar, occp, pobp, relp, wkhp]).astype(float)
    return X, y


def mock_generic(n, shift, seed):
    """Pipeline test for tasks other than income: random codes and a logistic label."""
    rng = np.random.default_rng(seed)
    d = len(FEATURES)
    X = np.column_stack([rng.integers(1, 6, n) if c else rng.integers(0, 60, n) for c in CAT]).astype(float)
    z = -1.0 + 0.04 * X[:, 0] - 0.5 * (X[:, 1] > 30) + 0.3 * (X[:, 2] == 1)
    if shift:
        z = z + 1.5 * ((X[:, 0] < 20) & (X[:, 2] != 1))
    y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return X, y


def split(n, fracs, rng):
    p = rng.permutation(n)
    cuts = np.cumsum((np.array(fracs) * n).astype(int))[:-1]
    return np.split(p, cuts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="CA"); ap.add_argument("--train-year", default="2014")
    ap.add_argument("--test-state", default=None); ap.add_argument("--test-year", default="2018")
    ap.add_argument("--data-dir", default="data"); ap.add_argument("--out", default="results_real")
    ap.add_argument("--m", type=int, default=15); ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--R", type=int, default=100, help="replications for D2a")
    ap.add_argument("--T", type=int, default=100000, help="D2a stream length")
    ap.add_argument("--R2b", type=int, default=20, help="random orders for D2b")
    ap.add_argument("--max-d2b", type=int, default=0, help="cap on D2b records per pool (0 = all)")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--methods", default="", help="comma list, e.g. none,adwin,hddm (default: all)")
    ap.add_argument("--task", default="income", choices=sorted(TASKS),
                    help="income = ACSIncome (default); coverage = ACSPublicCoverage")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--skip-d2b", action="store_true")
    a = ap.parse_args()
    ts = a.test_state or a.state
    set_task(a.task)
    tag = "mock" if a.mock else f"{a.state}{a.train_year}_{ts}{a.test_year}"
    if a.task != "income":
        tag = f"{a.task}_{tag}"
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    t0 = time.time()
    if a.mock:
        mk = mock_acs if a.task == "income" else mock_generic
        XA, yA = mk(60000, 0, 1); XB, yB = mk(60000, 1, 2)
    else:
        XA, yA = load_acs(a.state, a.train_year, a.data_dir, a.task)
        XB, yB = load_acs(ts, a.test_year, a.data_dir, a.task)
    print(f"loaded A {XA.shape} B {XB.shape} in {time.time() - t0:.0f}s")
    trA, vaA, rfA, poA = split(len(yA), [0.4, 0.2, 0.2, 0.2], rng)
    poB, rfB = split(len(yB), [0.5, 0.5], rng)

    rb = learn_rules(XA[trA], yA[trA], CAT, m_max=a.m, seed=a.seed)
    m = len(rb["cons"])
    tau, kv, nv = floors(rb, XA[vaA], yA[vaA])
    rmask = restart_mask(rb)
    print(f"learned {m} rules; floors {np.round(tau, 3).tolist()}")
    for line in describe(rb, FEATURES):
        print("  ", line)

    M = [membership(rb, XA[poA]), membership(rb, XB[poB])]
    C = [correctness(rb, yA[poA]), correctness(rb, yB[poB])]
    full = np.ones(m, bool)
    kA, nA = region_counts(M[0], C[0], full); kB, nB = region_counts(M[1], C[1], full)
    piA, piB = kA / np.maximum(nA, 1), kB / np.maximum(nB, 1)
    degraded = np.nonzero((nB > 0) & (piB < tau))[0]
    print("exact precision pool A:", np.round(piA, 3).tolist())
    print("exact precision pool B:", np.round(piB, 3).tolist())
    print("degraded after the switch (full rule base):", degraded.tolist())

    res = {"tag": tag, "mock": a.mock, "state": a.state, "train_year": a.train_year, "test_state": ts,
           "test_year": a.test_year, "task": a.task, "features": FEATURES, "excluded": EXCLUDED, "alpha": a.alpha,
           "rules": describe(rb, FEATURES), "cons": rb["cons"].tolist(), "tau": tau.tolist(),
           "val_k": kv.tolist(), "val_n": nv.tolist(), "piA": piA.tolist(), "piB": piB.tolist(),
           "shareA": (nA / len(poA)).tolist(), "shareB": (nB / len(poB)).tolist(),
           "degraded": degraded.tolist(), "restart_sets": [np.nonzero(r)[0].tolist() for r in rmask],
           "sizes": {"train": len(trA), "val": len(vaA), "refA": len(rfA), "poolA": len(poA),
                     "poolB": len(poB), "refB": len(rfB)}}

    # ---------------- D2a ----------------
    nu = a.T // 2
    idx = np.empty((a.R, a.T), np.int32)
    idx[:, :nu] = rng.integers(0, len(poA), (a.R, nu))
    idx[:, nu:] = rng.integers(0, len(poB), (a.R, a.T - nu))
    fid = np.where(np.arange(a.T) < nu, 0, 1)
    truth = Truth(M, C, tau, "exact")
    t1 = time.time()
    res["D2a"] = {"R": a.R, "T": a.T, "nu": nu,
                  "methods": run(M, C, idx, fid, tau, rmask, a.alpha, truth=truth, change_at=nu, methods=a.methods.split(",") if a.methods else None)}
    print(f"D2a done in {time.time() - t1:.0f}s")

    # ---------------- D2b ----------------
    if not a.skip_d2b:
        nAa = len(poA) if not a.max_d2b else min(a.max_d2b, len(poA))
        nBb = len(poB) if not a.max_d2b else min(a.max_d2b, len(poB))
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
        from rules import cp_interval
        lo, hi = cp_interval(kR, nR)
        res["refB_label"] = ["below" if (n > 0 and h < t) else ("above" if l >= t else "ambiguous")
                             for l, h, t, n in zip(lo, hi, tau, nR)]
        t1 = time.time()
        res["D2b"] = {"R": a.R2b, "T": T2, "nu": nAa,
                      "methods": run(M, C, idx2, fid2, tau, rmask, a.alpha, truth=truth2, change_at=nAa, methods=a.methods.split(",") if a.methods else None)}
        print(f"D2b done in {time.time() - t1:.0f}s")
    json.dump(res, open(os.path.join(a.out, f"folktables_{tag}.json"), "w"))
    print("saved", os.path.join(a.out, f"folktables_{tag}.json"), f"total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
