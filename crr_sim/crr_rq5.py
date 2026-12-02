"""
RQ5 (H6): conformal input diagnostic and an input-only retirement baseline.

Cells (m = 20 rule base of crr_sim.py, T steps, change at step nu (env NU, default 2000); shift Beta(SHIFT), default 4,1.5)
  N3d  : all rules at the floor (pi = tau = 0.80); inputs Uniform -> Beta(4, 1.5) at nu.
         Every retirement is false (benign covariate shift).
  CONC : all rules at 0.85; rules D = {0, 2, 6} drop to 0.70 at nu; inputs stay Uniform.
  BOTH : as CONC, and inputs also switch to Beta(4, 1.5) at nu.

Methods
  modeA : CRR Mode A (decides retirements); the diagnostic only labels them.
  input : input-only baseline: retires a rule when its conformal input martingale
          reaches 1/alpha'. Same martingale, same restarts.

Diagnostic: per rule and epoch, nonconformity s(x) = (x_1 - lo_1)/(hi_1 - lo_1), position inside the region
(fixed before the stream). Smoothed conformal p-value against all scores of the rule's
current substream; predictable histogram betting function (10 bins, discounted
counts, mixture over discounts 0.98 and 0.995); alarm at 1/alpha',
alpha' = alpha/m per epoch. Restart on region change (conservative overlap set).

Usage: python crr_rq5.py CELL R T SEED -> $OUT/RQ5_<CELL>.json
"""
import bisect, json, math, os, sys, time
import numpy as np
from crr_sim import make_rule_base, first_match

TAU, ALPHA = 0.80, 0.05
GRID_K = np.array([0.05, 0.10, 0.20, 0.40])
GAMMA = lambda e: 6.0 / (math.pi ** 2 * e ** 2)
SA, SB_ = (float(v) for v in os.environ.get('SHIFT', '4,1.5').split(','))
TWO = os.environ.get('TWO', '0') == '1'
NU = int(os.environ.get('NU', '2000'))
KB = 10
DISC = np.array([0.98, 0.995])   # mixture over two discount factors
EPS = DISC
D = np.array([0, 2, 6])


def run(cell, R, T, seed):
    rng = np.random.default_rng(seed)
    m = 20
    lo, hi, cons, ov = make_rule_base(m, 1000 + m)
    ctr, hw = (lo + hi) / 2, (hi - lo) / 2
    restart_mask = ov & np.triu(np.ones((m, m), bool), 1)
    lam = GRID_K / (1 - TAU)
    nu = NU
    a_in = ALPHA / m
    meths = ["modeA", "input"]
    act = {k: np.ones((R, m), bool) for k in meths}
    W = np.ones((R, m, len(lam))); ep = np.ones((R, m), int)
    logM = {k: np.zeros((R, m, len(DISC))) for k in meths}
    H = {k: np.ones((R, m, len(DISC), KB)) for k in meths}
    alarmed = {k: np.zeros((R, m), bool) for k in meths}     # input alarm in current epoch
    first_alarm_fire = {k: np.full((R, m), -1, int) for k in meths}
    nfire = {k: np.zeros((R, m), int) for k in meths}
    scores = {k: [[[] for _ in range(m)] for _ in range(R)] for k in meths}
    log = {k: [] for k in meths}       # (r, j, t, input_alarm, justified)

    def reset_diag(k, r, js):
        for j in js:
            scores[k][r][j] = []
            logM[k][r, j] = 0.0
            H[k][r, j] = 1.0
            alarmed[k][r, j] = False

    for t in range(T):
        shifted = t >= nu and cell in ("N3d", "BOTH")
        X = rng.beta(SA, SB_, size=(R, 2)) if shifted else rng.uniform(0, 1, size=(R, 2))
        if cell == "N3d":
            pi = np.full(m, TAU)
        else:
            pi = np.full(m, 0.85)
            if t >= nu:
                pi[D] = 0.70
        U = rng.random(R)
        for k in meths:
            fired, J = first_match(X, lo, hi, act[k])
            idx = np.nonzero(fired)[0]
            if idx.size == 0:
                continue
            Jf = J[idx]
            # ---- diagnostic update ----
            s = (X[idx, 0] - lo[Jf, 0]) / (hi[Jf, 0] - lo[Jf, 0])   # position along feature 1 inside the region
            V = rng.random(idx.size)
            p = np.empty(idx.size)
            for q, (r, j) in enumerate(zip(idx, Jf)):
                L = scores[k][r][j]
                gt = len(L) - bisect.bisect_right(L, s[q])
                bisect.insort(L, s[q])
                p[q] = (gt + V[q]) / len(L)
            p = 2 * np.minimum(p, 1 - p) if TWO else p   # two-sided: uniform if p is
            p = np.clip(p, 1e-12, 1.0)
            # predictable histogram betting function (discounted bin counts, Laplace start)
            b = np.minimum((p * KB).astype(int), KB - 1)
            Hc = H[k][idx, Jf]                                  # (n, E_DISC, KB)
            g = KB * Hc[np.arange(idx.size), :, b] / Hc.sum(2)  # (n, E_DISC)
            logM[k][idx, Jf] += np.log(g)
            Hc *= DISC[None, :, None]
            Hc[np.arange(idx.size), :, b] += 1.0
            H[k][idx, Jf] = Hc
            mix = np.log(np.exp(logM[k][idx, Jf]).mean(1) + 1e-300)
            newal = (mix >= math.log(1 / a_in)) & ~alarmed[k][idx, Jf]
            alarmed[k][idx[newal], Jf[newal]] = True
            nfire[k][idx, Jf] += 1
            # ---- retirement decision ----
            if k == "modeA":
                Z = (U[idx] < pi[Jf]).astype(float)
                W[idx, Jf] *= 1.0 + lam[None, :] * (TAU - Z)[:, None]
                alarm = W[idx, Jf].mean(1) >= 1.0 / (ALPHA / m * GAMMA(ep[idx, Jf]))
            else:
                alarm = newal
            ai, aj = idx[alarm], Jf[alarm]
            for r_, j_ in zip(ai, aj):
                justified = cell != "N3d" and t >= nu and j_ in D
                log[k].append((int(r_), int(j_), t, bool(alarmed[k][r_, j_]), bool(justified)))
                act[k][r_, j_] = False
                aff = np.nonzero(restart_mask[j_] & act[k][r_])[0]
                if k == "modeA":
                    W[r_, aff] = 1.0; ep[r_, aff] += 1
                reset_diag(k, r_, aff)

    out = {"two_sided": TWO, "shift": [SA, SB_], "cell": cell, "R": R, "T": T, "seed": seed, "nu": nu, "alpha": ALPHA, "alpha_in": a_in,
           "bins": KB, "discounts": DISC.tolist(), "D": D.tolist(), "methods": {}}
    for k in meths:
        L = log[k]
        out["methods"][k] = {
            "retirements": L,
            "n_ret": len(L),
            "runs_with_false": len({r for (r, j, t, a, ok) in L if not ok}),
            "runs_with_false_prechange": len({r for (r, j, t, a, ok) in L if not ok and t < nu}),
            "n_true": sum(ok for *_, ok in L),
            "label_true_input": sum(ok and a for (r, j, t, a, ok) in L),
            "label_false_input": sum((not ok) and a for (r, j, t, a, ok) in L),
        }
    return out


if __name__ == "__main__":
    cell, R, T, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    t0 = time.time()
    res = run(cell, R, T, seed)
    res["seconds"] = round(time.time() - t0, 1)
    od = os.environ.get("OUT", "results_v3"); os.makedirs(od, exist_ok=True)
    json.dump(res, open(f"{od}/RQ5_{cell}.json", "w"))
    print(cell, res["seconds"], "s")
