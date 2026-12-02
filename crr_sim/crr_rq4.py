"""
RQ4 (H5) decision quality + restart ablation + alpha/c sensitivity.

Scenario MULTI: m = 20 rule base of crr_sim.py, all rules at pi = 0.85,
degraded set D = {0, 2, 6} drops to pi_after at step nu.
Precision depends only on rule identity, so inherited traffic lands on
rules whose precision is known exactly.

Metrics per replication and method
  EE        : sum over decisions made by a degraded, still-active rule after nu of (tau - pi_after)
  false_ret : retirements of rules not in D, or of rules in D before nu
  true_ret  : retirements of rules in D at or after nu
  cov_false : share of steps whose full-rule-base rule J0 is a falsely retired rule
  cov_just  : share of steps whose J0 is a justifiably retired rule
  delay     : firings of each degraded rule from nu to its retirement (censored at T)

Usage: python crr_rq4.py NU R T SEED [ALPHA] [KMAX]  -> $OUT/RQ4_nu<NU>_a<ALPHA>_k<KMAX>.json
"""
import json, math, os, sys, time
import numpy as np
from crr_sim import make_rule_base, first_match, TUNED, W_BIN, PH_DELTA, PH_ALPHA, PH_MIN, MIXW
from scipy.stats import binom as _binom
from detectors import ADWIN, HDDMA

TAU, C = 0.80, 0.5
GAMMA = lambda e: 6.0 / (math.pi ** 2 * e ** 2)
D = np.array([0, 2, 6])
PI0, PI1 = 0.85, 0.70


def crit(level):
    s = -1
    for k in range(W_BIN + 1):
        if _binom.cdf(k, W_BIN, TAU) <= level:
            s = k
        else:
            break
    return s


def run(nu, R, T, seed, alpha=0.05, kmax=0.40, methods=None):
    rng = np.random.default_rng(seed)
    m = 20
    lo, hi, cons, ov = make_rule_base(m, 1000 + m)
    restart_mask = ov & np.triu(np.ones((m, m), bool), 1)
    grid = np.array([k for k in (0.05, 0.10, 0.20, 0.40) if k <= kmax + 1e-12])
    lam = grid / (1 - TAU)
    G = len(lam)
    methods = methods or ["none", "modeA", "modeA_noR", "modeB", "cs", "binomT", "phT"]
    isD = np.zeros(m, bool); isD[D] = True

    act = {k: np.ones((R, m), bool) for k in methods}
    ret_t = {k: np.full((R, m), -1, int) for k in methods}
    W = {k: np.ones((R, m, G)) for k in methods if k.startswith("modeA")}
    SB = np.zeros((R, m, G)); ep = {k: np.ones((R, m), int) for k in methods}
    base = lambda k: k[:-4] if k.endswith("_noR") else k                    # *_noR: same statistic, no restarts
    SM = {k: np.zeros((R, m, G)) for k in methods if base(k) in MIXW}; kM = {k: np.zeros((R, m), int) for k in methods if base(k) in MIXW}
    # Mode B variants: modeB_noR (no restarts); modeBR<n> (Mode B-R, horizon n firings, renewal at expiry, Remark 1)
    SBx = {k: np.zeros((R, m, G)) for k in methods if k.startswith("modeB") and k != "modeB"}
    kBR = {k: np.zeros((R, m), int) for k in methods if k.startswith("modeBR")}
    nBR = {k: int(k[6:]) for k in methods if k.startswith("modeBR")}
    bn = np.zeros((R, m), int); bs = np.zeros((R, m), int); bc = crit(TUNED["p_lvl"])
    P = [np.zeros((R, m)) for _ in range(4)]
    csW = np.ones((R, m)); csn = np.zeros((R, m)); csmu = np.full((R, m), 0.5); csv = np.full((R, m), 0.25)
    EE = {k: np.zeros(R) for k in methods}
    covF = {k: np.zeros(R) for k in methods}; covJ = {k: np.zeros(R) for k in methods}
    fa = {k: np.zeros((R, m), int) for k in methods}          # firings after nu, per rule
    delay = {k: np.full((R, m), -1, int) for k in methods}
    false_mask = {k: np.zeros((R, m), bool) for k in methods}
    allact = np.ones((R, m), bool)

    adw = ADWIN(R * m); hdd = HDDMA((R, m))
    for t in range(T):
        X = rng.uniform(0, 1, size=(R, 2))
        pi = np.full(m, PI0)
        if t >= nu:
            pi[D] = PI1
        U = rng.random(R)
        f0, J0 = first_match(X, lo, hi, allact)
        for k in methods:
            # coverage loss from the oracle full rule base's perspective
            hitret = f0 & ~act[k][np.arange(R), J0]
            if hitret.any():
                r_ = np.nonzero(hitret)[0]
                fm = false_mask[k][r_, J0[r_]]
                covF[k][r_[fm]] += 1; covJ[k][r_[~fm]] += 1
            fired, J = first_match(X, lo, hi, act[k])
            idx = np.nonzero(fired)[0]
            if idx.size == 0:
                continue
            Jf = J[idx]
            Z = (U[idx] < pi[Jf]).astype(float)
            if t >= nu:
                dd = isD[Jf]
                EE[k][idx[dd]] += TAU - PI1
                fa[k][idx, Jf] += 1
            if k == "none":
                continue
            if k.startswith("modeA"):
                Wk = W[k]
                Wk[idx, Jf] *= 1.0 + lam[None, :] * (TAU - Z)[:, None]
                alarm = Wk[idx, Jf].mean(1) >= 1.0 / (alpha / m * GAMMA(ep[k][idx, Jf]))
            elif k == "modeB":
                SB[idx, Jf] = (1.0 + lam[None, :] * (TAU - Z)[:, None]) * (SB[idx, Jf] + 1.0)
                alarm = SB[idx, Jf].mean(1) >= T / (alpha / m * GAMMA(ep[k][idx, Jf]))
            elif k in SBx:
                SBx[k][idx, Jf] = (1.0 + lam[None, :] * (TAU - Z)[:, None]) * (SBx[k][idx, Jf] + 1.0)
                nh = nBR.get(k, T)
                alarm = SBx[k][idx, Jf].mean(1) >= nh / (alpha / m * GAMMA(ep[k][idx, Jf]))
                if k in kBR:                       # renewal: the epoch closes at its n-th firing without an alarm
                    kBR[k][idx, Jf] += 1
                    exp_ = (~alarm) & (kBR[k][idx, Jf] >= nh)
                    ri, rj = idx[exp_], Jf[exp_]
                    SBx[k][ri, rj] = 0.0; kBR[k][ri, rj] = 0; ep[k][ri, rj] += 1
            elif base(k) in MIXW:
                kM[k][idx, Jf] += 1
                w = MIXW[base(k)](kM[k][idx, Jf].astype(float))
                SM[k][idx, Jf] = (1.0 + lam[None, :] * (TAU - Z)[:, None]) * (SM[k][idx, Jf] + w[:, None])
                alarm = SM[k][idx, Jf].mean(1) >= 1.0 / (alpha / m * GAMMA(ep[k][idx, Jf]))
            elif k == "binomT":
                bn[idx, Jf] += 1; bs[idx, Jf] += Z.astype(int)
                full = bn[idx, Jf] >= W_BIN
                alarm = full & (bs[idx, Jf] <= bc)
                bn[idx[full], Jf[full]] = 0; bs[idx[full], Jf[full]] = 0
            elif k == "cs":
                i = csn[idx, Jf] + 1
                lm = np.minimum(np.sqrt(2 * np.log(m / alpha) / (csv[idx, Jf] * i * np.log(1 + i))), C / (1 - TAU))
                csW[idx, Jf] *= 1.0 + lm * (TAU - Z)
                mu = (csmu[idx, Jf] * i + Z) / (i + 1)
                v = (csv[idx, Jf] * i + (Z - mu) ** 2) / (i + 1)
                csn[idx, Jf], csmu[idx, Jf], csv[idx, Jf] = i, mu, v
                alarm = csW[idx, Jf] >= m / alpha
            elif k == "adwin":
                alarm = adw.update(idx * m + Jf, 1.0 - Z)
            elif k == "hddm":
                alarm = hdd.update(idx, Jf, 1.0 - Z)
            elif k == "phT":
                e = 1.0 - Z
                n = P[0][idx, Jf] + 1
                mean = P[1][idx, Jf] + (e - P[1][idx, Jf]) / n
                s = PH_ALPHA * P[2][idx, Jf] + (e - mean - PH_DELTA)
                mn = np.minimum(P[3][idx, Jf], s)
                P[0][idx, Jf], P[1][idx, Jf], P[2][idx, Jf], P[3][idx, Jf] = n, mean, s, mn
                alarm = (n >= PH_MIN) & (s - mn > TUNED["ph_thr"])
            ai, aj = idx[alarm], Jf[alarm]
            if ai.size:
                act[k][ai, aj] = False
                ret_t[k][ai, aj] = t
                justified = isD[aj] & (t >= nu)
                false_mask[k][ai, aj] = ~justified
                delay[k][ai[justified], aj[justified]] = fa[k][ai[justified], aj[justified]]
                if k in ("modeA", "modeB") or k in MIXW or k in kBR:
                    for r_, j_ in zip(ai, aj):
                        aff = restart_mask[j_] & act[k][r_]
                        if k == "modeA":
                            W[k][r_, aff] = 1.0
                        elif k == "modeB":
                            SB[r_, aff] = 0.0
                        elif k in kBR:
                            SBx[k][r_, aff] = 0.0; kBR[k][r_, aff] = 0
                        else:   # new epoch: statistic and firing counter restart
                            SM[k][r_, aff] = 0.0; kM[k][r_, aff] = 0
                        ep[k][r_, aff] += 1

    out = {"nu": nu, "R": R, "T": T, "seed": seed, "alpha": alpha, "grid_k": grid.tolist(),
           "D": D.tolist(), "pi0": PI0, "pi1": PI1, "tau": TAU, "methods": {}}
    for k in methods:
        rt = ret_t[k] >= 0
        fm = false_mask[k] & rt
        tm = rt & ~false_mask[k]
        out["methods"][k] = {
            "EE_mean": float(EE[k].mean()), "EE_sd": float(EE[k].std(ddof=1)),
            "EE": EE[k].tolist(),
            "runs_with_false": int(fm.any(1).sum()),
            "false_ret_total": int(fm.sum()), "true_ret_total": int(tm.sum()),
            "recall": float(tm[:, D].sum() / (R * len(D))),
            "cov_false": float(covF[k].mean() / T), "cov_just": float(covJ[k].mean() / T),
            "delay": {int(j): delay[k][:, j].tolist() for j in D},
            "fires_after": {int(j): fa[k][:, j].tolist() for j in D},
        }
    return out


if __name__ == "__main__":
    nu, R, T, seed = (int(a) for a in sys.argv[1:5])
    alpha = float(sys.argv[5]) if len(sys.argv) > 5 else 0.05
    kmax = float(sys.argv[6]) if len(sys.argv) > 6 else 0.40
    meth = sys.argv[7].split(",") if len(sys.argv) > 7 else None
    t0 = time.time()
    res = run(nu, R, T, seed, alpha, kmax, meth)
    res["seconds"] = round(time.time() - t0, 1)
    od = os.environ.get("OUT", "results_v3"); os.makedirs(od, exist_ok=True)
    tag = f"RQ4_nu{nu}_a{alpha}_k{kmax}" + ("_" + "-".join(meth) if meth else "")
    json.dump(res, open(f"{od}/{tag}.json", "w"))
    print(tag, res["seconds"], "s")
