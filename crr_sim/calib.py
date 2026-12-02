"""
Size-matching for the heuristic baselines.

Runs a null cell with NO retirements and records, for every replication, the
largest Page-Hinkley statistic and the smallest window binomial p-value seen
over all rules and the whole horizon. Under the null every alarm is a false
retirement, and FWER = P(first alarm occurs), so:
  PH threshold   = 95th percentile of the per-run maximum statistic
  binomial level = 5th percentile of the per-run minimum p-value
Usage: python calib.py CELL M R T SEED  -> results/calib_<cell>_m<M>.json
"""
import json, sys, os, numpy as np
from scipy.stats import binom
import crr_sim as S


def run(cell, m, R, T, seed):
    rng = np.random.default_rng(seed)
    lo, hi, cons, ov = S.make_rule_base(m, 1000 + m)
    active = np.ones((R, m), bool)
    cdf = binom.cdf(np.arange(S.W_BIN + 1), S.W_BIN, S.TAU)
    n = np.zeros((R, m)); mean = np.zeros((R, m)); s = np.zeros((R, m)); mn = np.zeros((R, m))
    bn = np.zeros((R, m), int); bs = np.zeros((R, m), int)
    max_ph = np.zeros(R); min_p = np.ones(R)
    state = np.zeros((R, m), int); X = rng.uniform(0, 1, (R, 2)); last_pred = np.zeros(R, int)
    for t in range(T):
        if cell == "N2":
            X = np.abs(X + rng.normal(0, 0.05, (R, 2))); X = np.where(X > 1, 2 - X, X)
            flip = rng.random((R, m)) > 0.99; state = np.where(flip, 1 - state, state)
            pi = np.where(state == 1, S.TAU + 0.10, S.TAU)
        elif cell == "N4":
            stay = last_pred == 1
            Xs = np.abs(X + rng.normal(0, 0.03, (R, 2))); Xs = np.where(Xs > 1, 2 - Xs, Xs)
            X = np.where(stay[:, None], Xs, rng.uniform(0, 1, (R, 2)))
            pi = np.full((R, m), S.TAU)
        else:
            X = rng.uniform(0, 1, (R, 2)); pi = np.full((R, m), S.TAU)
        fired, J = S.first_match(X, lo, hi, active)
        idx = np.nonzero(fired)[0]; Jf = J[idx]
        Z = (rng.random(idx.size) < pi[idx, Jf]).astype(float)
        e = 1 - Z
        nn = n[idx, Jf] + 1; mm = mean[idx, Jf] + (e - mean[idx, Jf]) / nn
        ss = S.PH_ALPHA * s[idx, Jf] + (e - mm - S.PH_DELTA); mmn = np.minimum(mn[idx, Jf], ss)
        n[idx, Jf], mean[idx, Jf], s[idx, Jf], mn[idx, Jf] = nn, mm, ss, mmn
        stat = np.where(nn >= S.PH_MIN, ss - mmn, 0.0)
        np.maximum.at(max_ph, idx, stat)
        bn[idx, Jf] += 1; bs[idx, Jf] += Z.astype(int)
        full = bn[idx, Jf] >= S.W_BIN
        if full.any():
            fi, fj = idx[full], Jf[full]
            p = cdf[bs[fi, fj]]
            np.minimum.at(min_p, fi, p)
            bn[fi, fj] = 0; bs[fi, fj] = 0
        if cell == "N4":
            last_pred = np.where(fired, cons[J], 0)
    return max_ph, min_p


if __name__ == "__main__":
    cell, m, R, T, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    max_ph, min_p = run(cell, m, R, T, seed)
    os.makedirs("results", exist_ok=True)
    json.dump({"cell": cell, "m": m, "R": R, "T": T, "seed": seed,
               "max_ph": max_ph.tolist(), "min_p": min_p.tolist()},
              open(f"results/calib_{cell}_m{m}.json", "w"))
    print("done", cell, m)
