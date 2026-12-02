"""Descriptive CRR runs on a single real stream (Table 3: Elec2; drift-locality benchmark).

No rule-level ground truth is assumed, so the output reports alarm behaviour only
(how many rules each method retires, and when), with no accuracy claims.

Records are used in their given order:
    first --train-frac  -> rule learning
    next  --val-frac    -> floors
    rest                -> the monitored stream (one pass, R = 1)

Sources
  --elec2               Elec2 via river.datasets.Elec2 (downloads on first use)
  --csv FILE --label COL [--cat COL1,COL2] [--drop COL1,...]
                        any CSV in stream order; the label must be binary (0/1, or two values)

Examples
  python run_stream_csv.py --elec2
  python run_stream_csv.py --csv elec2.csv --label class --cat day --drop date
  python run_stream_csv.py --csv benchmark.csv --label y --tag locality
"""
import argparse, json, os, time
import numpy as np
from rules import learn_rules, floors, membership, correctness, restart_mask, region_counts, describe
from crr_engine import run


def load_elec2():
    from river import datasets
    rows, ys = [], []
    for x, y in datasets.Elec2():
        rows.append(x); ys.append(int(bool(y)))
    names = [k for k in rows[0].keys() if k != "date"]
    X = np.array([[float(r[k]) for k in names] for r in rows])
    cat = np.array([k == "day" for k in names])
    return X, np.array(ys), names, cat


def load_csv(path, label, cat_cols, drop):
    import pandas as pd
    df = pd.read_csv(path)
    yraw = df[label]
    vals = sorted(yraw.unique().tolist(), key=str)
    if len(vals) != 2:
        raise SystemExit(f"label {label} has {len(vals)} values; a binary label is required")
    y = (yraw == vals[1]).astype(int).to_numpy()
    df = df.drop(columns=[label] + [c for c in drop if c in df.columns])
    for c in df.columns:
        if df[c].dtype == object:
            df[c] = df[c].astype("category").cat.codes
            if c not in cat_cols:
                cat_cols.append(c)
    names = list(df.columns)
    return df.to_numpy(dtype=float), y, names, np.array([c in cat_cols for c in names]), vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--elec2", action="store_true"); ap.add_argument("--csv")
    ap.add_argument("--label"); ap.add_argument("--cat", default=""); ap.add_argument("--drop", default="")
    ap.add_argument("--tag", default=None); ap.add_argument("--out", default="results_real")
    ap.add_argument("--train-frac", type=float, default=0.10); ap.add_argument("--val-frac", type=float, default=0.10)
    ap.add_argument("--m", type=int, default=15); ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--methods", default="", help="comma list, e.g. none,adwin,hddm (default: all)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.elec2:
        X, y, names, cat = load_elec2(); tag = a.tag or "elec2"; labels = [0, 1]
    elif a.csv:
        X, y, names, cat, labels = load_csv(a.csv, a.label, [c for c in a.cat.split(",") if c],
                                            [c for c in a.drop.split(",") if c])
        tag = a.tag or os.path.splitext(os.path.basename(a.csv))[0]
    else:
        raise SystemExit("give --elec2 or --csv FILE --label COL")
    n = len(y); ntr = int(a.train_frac * n); nva = int(a.val_frac * n)
    rb = learn_rules(X[:ntr], y[:ntr], cat, m_max=a.m, seed=a.seed)
    m = len(rb["cons"])
    tau, kv, nv = floors(rb, X[ntr:ntr + nva], y[ntr:ntr + nva])
    rmask = restart_mask(rb)
    S = slice(ntr + nva, n)
    M = [membership(rb, X[S])]; C = [correctness(rb, y[S])]
    T = M[0].shape[0]
    print(f"{tag}: {n} records; {m} rules; stream of {T}")
    for line in describe(rb, names):
        print("  ", line)
    t0 = time.time()
    out = run(M, C, np.arange(T)[None, :], np.zeros(T, int), tau, rmask, a.alpha, methods=a.methods.split(",") if a.methods else None)
    # descriptive: realised precision of each rule over the stream, by quarter, under the full rule base
    q = np.array_split(np.arange(T), 4)
    full = np.ones(m, bool)
    quarters = []
    for part in q:
        k, nn = region_counts(M[0][part], C[0][part], full)
        quarters.append({"k": k.tolist(), "n": nn.tolist()})
    res = {"tag": tag, "n": n, "train": ntr, "val": nva, "T": T, "features": names, "label_values": [str(v) for v in labels],
           "rules": describe(rb, names), "tau": tau.tolist(), "val_k": kv.tolist(), "val_n": nv.tolist(),
           "restart_sets": [np.nonzero(r)[0].tolist() for r in rmask], "quarters": quarters,
           "methods": {k: {"log": v["log"], "fires": v["fires"][0]} for k, v in out.items()}}
    json.dump(res, open(os.path.join(a.out, f"stream_{tag}.json"), "w"))
    for k, v in out.items():
        print(f"  {k:7s} retirements: {len(v['log'])}")
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
