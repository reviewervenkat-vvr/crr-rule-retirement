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
from crr_sim import make_rule_base, first_match, TUNED, W_BIN, PH_DELTA, PH_ALPHA, PH_MIN
from scipy.stats import binom as _binom
from detectors import ADWIN, HDDMA, _SZ

TAU, C = 0.80, 0.5
_GS = os.environ.get("GAMMA_SCHED", "pi2")
GAMMA = {"pi2": lambda e: 6.0 / (math.pi ** 2 * e ** 2),
         "harm": lambda e: 1.0 / (e * (e + 1.0)),
         "geom": lambda e: 0.5 ** e}[_GS]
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
    methods = methods or ["none", "oracle", "modeA", "modeA_noR", "plugA", "plugA_noR", "modeB"]
    isD = np.zeros(m, bool); isD[D] = True

    act = {k: np.ones((R, m), bool) for k in methods}
    ret_t = {k: np.full((R, m), -1, int) for k in methods}
    W = {k: np.ones((R, m, G)) for k in methods if k.startswith("modeA")}
    SB = np.zeros((R, m, G)); ep = {k: np.ones((R, m), int) for k in methods}
    bn = np.zeros((R, m), int); bs = np.zeros((R, m), int); bc = crit(TUNED["p_lvl"])
    P = [np.zeros((R, m)) for _ in range(4)]
    csW = np.ones((R, m)); csn = np.zeros((R, m)); csmu = np.full((R, m), 0.5); csv = np.full((R, m), 0.25)
    EE = {k: np.zeros(R) for k in methods}
    covF = {k: np.zeros(R) for k in methods}; covJ = {k: np.zeros(R) for k in methods}
    fa = {k: np.zeros((R, m), int) for k in methods}          # firings after nu, per rule
    delay = {k: np.full((R, m), -1, int) for k in methods}
    false_mask = {k: np.zeros((R, m), bool) for k in methods}
    allact = np.ones((R, m), bool)
    plW = {k: np.ones((R, m)) for k in methods if k.startswith("plugA")}
    pln = {k: np.zeros((R, m)) for k in methods if k.startswith("plugA")}
    plmu = {k: np.full((R, m), 0.5) for k in methods if k.startswith("plugA")}
    plv = {k: np.full((R, m), 0.25) for k in methods if k.startswith("plugA")}
    # end-to-end: expected wrong rule decisions, default decisions, inherited decisions (pre / post nu)
    errR = {k: np.zeros((R, 2)) for k in methods}; ndef = {k: np.zeros((R, 2)) for k in methods}
    nall = np.zeros(2); inh = {k: np.zeros(R) for k in methods}; inh_err = {k: np.zeros(R) for k in methods}

    adw = ADWIN(R * m); hdd = HDDMA((R, m))
    gadw = ADWIN(R); ema = np.full((R, m), 0.85); emn = np.zeros((R, m)); model_alarms = np.zeros(R, int)
    for t in range(T):
        X = rng.uniform(0, 1, size=(R, 2))
        pi = np.full(m, PI0)
        if t >= nu:
            pi[D] = PI1
        U = rng.random(R)
        nall[int(t >= nu)] += R
        f0, J0 = first_match(X, lo, hi, allact)
        for k in methods:
            # coverage loss from the oracle full rule base's perspective
            hitret = f0 & ~act[k][np.arange(R), J0]
            if hitret.any():
                r_ = np.nonzero(hitret)[0]
                fm = false_mask[k][r_, J0[r_]]
                covF[k][r_[fm]] += 1; covJ[k][r_[~fm]] += 1
            if k == "oracle" and t == nu:
                act[k][:, D] = False; ret_t[k][:, D] = t
            fired, J = first_match(X, lo, hi, act[k])
            ph_ = int(t >= nu)
            ndef[k][~fired, ph_] += 1
            idx = np.nonzero(fired)[0]
            if idx.size == 0:
                continue
            Jf = J[idx]
            errR[k][idx, ph_] += 1.0 - pi[Jf]
            if ph_:
                moved = f0[idx] & (J0[idx] != Jf)
                inh[k][idx[moved]] += 1; inh_err[k][idx[moved]] += 1.0 - pi[Jf[moved]]
            Z = (U[idx] < pi[Jf]).astype(float)
            if t >= nu:
                dd = isD[Jf]
                EE[k][idx[dd]] += TAU - PI1
                fa[k][idx, Jf] += 1
            if k in ("none", "oracle"):
                continue
            if k.startswith("modeA"):
                Wk = W[k]
                Wk[idx, Jf] *= 1.0 + lam[None, :] * (TAU - Z)[:, None]
                alarm = Wk[idx, Jf].mean(1) >= 1.0 / (alpha / m * GAMMA(ep[k][idx, Jf]))
            elif k == "modeB":
                SB[idx, Jf] = (1.0 + lam[None, :] * (TAU - Z)[:, None]) * (SB[idx, Jf] + 1.0)
                alarm = SB[idx, Jf].mean(1) >= T / (alpha / m * GAMMA(ep[k][idx, Jf]))
            elif k.startswith("plugA"):
                i = pln[k][idx, Jf] + 1
                aje = alpha / m * GAMMA(ep[k][idx, Jf])
                lm = np.minimum(np.sqrt(2 * np.log(1 / aje) / (plv[k][idx, Jf] * i * np.log(1 + i))), C / (1 - TAU))
                plW[k][idx, Jf] *= 1.0 + lm * (TAU - Z)
                mu = (plmu[k][idx, Jf] * i + Z) / (i + 1)
                v = (plv[k][idx, Jf] * i + (Z - mu) ** 2) / (i + 1)
                pln[k][idx, Jf], plmu[k][idx, Jf], plv[k][idx, Jf] = i, mu, v
                alarm = plW[k][idx, Jf] >= 1.0 / aje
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
            elif k == "modelADW":
                # model-level detector: one ADWIN on the error stream of the whole rule base (per run);
                # on an alarm, retire the active rule with the lowest recent precision (EMA, >= 30 firings)
                ema[idx, Jf] += 0.02 * (Z - ema[idx, Jf]); emn[idx, Jf] += 1
                galarm = gadw.update(idx, 1.0 - Z)
                alarm = np.zeros(idx.size, bool)
                for q in np.nonzero(galarm)[0]:
                    r_ = idx[q]
                    cand = act[k][r_] & (emn[r_] >= 30)
                    if cand.any():
                        jbest = int(np.argmin(np.where(cand, ema[r_], np.inf)))
                        model_alarms[r_] += 1
                        # retire jbest: mark via a one-off alarm entry
                        act[k][r_, jbest] = False; ret_t[k][r_, jbest] = t
                        justified = isD[jbest] & (t >= nu)
                        false_mask[k][r_, jbest] = ~justified
                        if justified: delay[k][r_, jbest] = fa[k][r_, jbest]
                    gadw.buf[r_ * _SZ:(r_ + 1) * _SZ] = 0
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
                if k in ("modeA", "modeB", "plugA"):
                    for r_, j_ in zip(ai, aj):
                        aff = restart_mask[j_] & act[k][r_]
                        if k == "modeA":
                            W[k][r_, aff] = 1.0
                        elif k == "modeB":
                            SB[r_, aff] = 0.0
                        else:
                            plW[k][r_, aff] = 1.0; pln[k][r_, aff] = 0
                            plmu[k][r_, aff] = 0.5; plv[k][r_, aff] = 0.25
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
            "errR_pre": errR[k][:, 0].tolist(), "errR_post": errR[k][:, 1].tolist(),
            "ndef_pre": ndef[k][:, 0].tolist(), "ndef_post": ndef[k][:, 1].tolist(),
            "inh": inh[k].tolist(), "inh_err": inh_err[k].tolist(),
            "steps_pre": float(nall[0] / R), "steps_post": float(nall[1] / R),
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
    tag = f"REV_nu{nu}_a{alpha}_k{kmax}" + ("_" + "-".join(meth) if meth else "")
    json.dump(res, open(f"{od}/{tag}.json", "w"))
    print(tag, res["seconds"], "s")
