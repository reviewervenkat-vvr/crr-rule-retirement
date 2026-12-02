"""
CRR extensions (v1.31): delayed labels (DELAY=d), rule-dependent selective labels
(SELECT=all|audit|biased, AUDIT_Q=q) and a SPLIT cell whose precision varies inside regions.
Based on crr_sim.py; with DELAY=0 and SELECT=all the code paths are those of crr_sim.py.

CRR synthetic study (validity H1/H2 and delay H4).

Vectorised over R independent replications. Each replication streams T steps
through a fixed first-match rule base of m axis-aligned boxes in [0,1]^2.
Labels are generated so that the conditional precision of each firing rule is
known exactly (ground truth by construction).

Methods
  modeA   : CRR Mode A, grid-mixture betting wealth, retire at 1/alpha_{j,e}
  modeB   : CRR Mode B, Shiryaev-Roberts mixture, retire at A_{j,e}
  binom   : repeated exact binomial test every W firings at level alpha
  binomB  : same at level alpha/m (Bonferroni over rules, not over time)
  ph      : per-rule Page-Hinkley on the error stream (River-style defaults)

Usage: python crr_sim.py CELL M R T SEED   (writes results/<cell>_m<M>.json)
"""
import json, math, sys, time, os
import numpy as np
from detectors import ADWIN, HDDMA
from scipy.stats import binom

TAU = 0.80          # precision floor for every rule
ALPHA = float(os.environ.get('ALPHA', 0.05))
DIP_END = int(os.environ.get('DIP_END', 10**12))   # precision returns to base after this step (ALT only)
C = 0.5             # bet range constant: lambda <= C/(1-tau)
GRID_K = np.array([float(x) for x in os.environ['GRID'].split(',')]) if os.environ.get('GRID') else np.array([0.05, 0.10, 0.20, 0.40])   # lambda*(1-tau) values, all <= C
MIX_C = 1.0 / 3.3878     # normaliser for the sensitivity weights c/(s ln^2(s+1)); 3.3878 bounds the sum from above
MIXW = {"modeM": lambda s: 1.0 / (s * (s + 1.0)), "modeMs": lambda s: MIX_C / (s * np.log(s + 1.0) ** 2)}
GAMMA = lambda e: 6.0 / (math.pi ** 2 * e ** 2)   # restarts never occur in the single-rule ALT/N cells' failing paths except via retirements
W_BIN = 100         # window for repeated binomial tests
PH_DELTA, PH_THR, PH_ALPHA, PH_MIN = 0.005, 50.0, 0.9999, 30
DELAY = int(os.environ.get('DELAY', 0))
DMODE = os.environ.get('DELAY_MODE', 'fixed')   # fixed | geom (geometric, mean DELAY) | label (DELAY if the decision was wrong, else 0)
SELECT = os.environ.get('SELECT', 'all')
AUDIT_Q = float(os.environ.get('AUDIT_Q', 1.0))
KCHK = 50
TUNED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "tuned.json")))


def make_rule_base(m, seed):
    rng = np.random.default_rng(seed)
    centre = rng.uniform(0, 1, size=(m, 2))
    half = rng.uniform(0.12, 0.30, size=(m, 2))
    lo = np.clip(centre - half, 0, 1)
    hi = np.clip(centre + half, 0, 1)
    cons = rng.integers(0, 2, size=m)
    # conservative overlap matrix: ov[r, j] = boxes r and j intersect
    ov = np.all((lo[:, None, :] <= hi[None, :, :]) & (lo[None, :, :] <= hi[:, None, :]), axis=2)
    return lo, hi, cons, ov


class Methods:
    def __init__(self, R, m, T):
        self.R, self.m = R, m
        lam = GRID_K / (1 - TAU)
        self.lam = lam
        self.G = len(lam)
        keys = ("modeA", "modeB", "binom", "binomB", "ph", "phT", "binomT", "cs", "adwin", "hddm", "modeM", "modeMs")
        sel = os.environ.get("METHODS")
        if sel:
            keys = tuple(k for k in keys if k in sel.split(","))
        self.active = {k: np.ones((R, m), bool) for k in keys}
        self.retired_at = {k: np.full((R, m), -1, int) for k in self.active}
        # Mode A
        self.WA = np.ones((R, m, self.G))
        self.epA = np.ones((R, m), int)
        # Mode B
        self.SB = np.zeros((R, m, self.G))
        self.epB = np.ones((R, m), int)
        self.nB = T                      # declared horizon in firings (upper bound)
        # change-time mixtures without horizon: R_k = f_k (R_{k-1} + w_k), k = firings since the epoch began
        self.SM = {k: np.zeros((R, m, self.G)) for k in ("modeM", "modeMs")}
        self.kM = {k: np.zeros((R, m), int) for k in ("modeM", "modeMs")}
        self.epM = {k: np.ones((R, m), int) for k in ("modeM", "modeMs")}
        # binomial windows
        self.bn = {k: np.zeros((R, m), int) for k in ("binom", "binomB", "binomT")}
        self.bs = {k: np.zeros((R, m), int) for k in ("binom", "binomB", "binomT")}
        self.bcrit = {"binom": self._crit(ALPHA), "binomB": self._crit(ALPHA / m), "binomT": self._crit(TUNED["p_lvl"])}
        # Page-Hinkley
        self.ph = {k: [np.zeros((R, m)) for _ in range(4)] for k in ("ph", "phT")}
        self.ph_thr = {"ph": PH_THR, "phT": TUNED["ph_thr"]}
        # betting confidence sequence (predictable plug-in bets), Bonferroni over rules, no restarts
        self.cs_W = np.ones((R, m)); self.cs_n = np.zeros((R, m))
        self.cs_mu = np.full((R, m), 0.5); self.cs_v = np.full((R, m), 0.25)
        # ADWIN and HDDM-A on each rule's error stream (river defaults)
        self.adw = ADWIN(R * m)
        self.hddm = HDDMA((R, m))
        # firing counters (per method active set, for delay measurement)
        self.fires = {k: np.zeros((R, m), int) for k in self.active}
        self.ndef = {k: np.zeros(R) for k in self.active}

    @staticmethod
    def _crit(level):
        # largest s with P(Binom(W, TAU) <= s) <= level ; reject if correct <= s
        s = -1
        for k in range(W_BIN + 1):
            if binom.cdf(k, W_BIN, TAU) <= level:
                s = k
            else:
                break
        return s

    def thrA(self, r, j):
        return 1.0 / (ALPHA / self.m * GAMMA(self.epA[r, j]))

    def thrB(self, r, j):
        return self.nB / (ALPHA / self.m * GAMMA(self.epB[r, j]))


def first_match(X, lo, hi, active):
    mem = np.all((X[:, None, :] >= lo[None]) & (X[:, None, :] <= hi[None]), axis=2)
    eff = mem & active
    fired = eff.any(1)
    J = np.argmax(eff, axis=1)
    return fired, J


def run(cell, m, R, T, seed, nu=None, drop_rule=None, pi_after=None):
    rng = np.random.default_rng(seed)
    lo, hi, cons, ov = make_rule_base(m, 1000 + m)
    M = Methods(R, m, T)
    later = np.triu(np.ones((m, m), bool), 1)          # later[r, j] = j > r
    restart_mask = ov & later                             # conservative D_r

    # precision schedule
    base = {"N0": TAU, "N1": TAU + 0.05, "N2": None, "N3": TAU, "N4": TAU, "ALT": TAU + 0.05, "SPLIT": None}[cell]
    state = np.zeros((R, m), int)                         # for N2
    X = rng.uniform(0, 1, size=(R, 2))
    last_pred = np.zeros(R, int)
    # delay bookkeeping for ALT
    fires_after = {k: np.zeros(R, int) for k in M.active}
    detect_fire = {k: np.full(R, -1, int) for k in M.active}
    pre_false = {k: np.zeros(R, bool) for k in M.active}
    PEND = {k: [np.full((R, m), -1, int), np.zeros((R, m), int)] for k in ("modeA", "modeB")}
    ARR = {k: np.full((R, m), -1, int) for k in ("modeA", "modeB")}
    DRNG = np.random.default_rng(seed + 99991)

    def retire(k, ai, aj, t):
            if ai.size:
                M.active[k][ai, aj] = False
                M.retired_at[k][ai, aj] = t
                if cell == "ALT":
                    d = aj == drop_rule
                    sel = ai[d]
                    if t >= nu:
                        first = detect_fire[k][sel] < 0
                        detect_fire[k][sel[first]] = fires_after[k][sel[first]]
                    else:
                        pre_false[k][sel] = True
                if k in ("modeA", "modeB", "modeM", "modeMs"):
                    for r_, j_ in zip(ai, aj):
                        aff = restart_mask[j_] & M.active[k][r_]
                        if k == "modeA":
                            M.WA[r_, aff] = 1.0; M.epA[r_, aff] += 1
                            if DELAY > 0: ARR[k][r_, aff] = -1
                        elif k == "modeB":
                            M.SB[r_, aff] = 0.0; M.epB[r_, aff] += 1
                            if DELAY > 0: ARR[k][r_, aff] = -1
                        else:
                            M.SM[k][r_, aff] = 0.0; M.kM[k][r_, aff] = 0; M.epM[k][r_, aff] += 1

    for t in range(T):
        # ---- inputs ----
        if cell == "N2":
            X = np.abs(X + rng.normal(0, 0.05, size=(R, 2)))
            X = np.where(X > 1, 2 - X, X)
        elif cell == "N3":
            if t < T // 2:
                X = rng.uniform(0, 1, size=(R, 2))
            else:
                X = rng.beta(4, 1.5, size=(R, 2))       # benign covariate shift
        elif cell == "N4":
            stay = last_pred == 1
            Xn = rng.uniform(0, 1, size=(R, 2))
            Xs = np.abs(X + rng.normal(0, 0.03, size=(R, 2)))
            Xs = np.where(Xs > 1, 2 - Xs, Xs)
            X = np.where(stay[:, None], Xs, Xn)
        else:
            X = rng.uniform(0, 1, size=(R, 2))

        # ---- precision of each rule at this step (predictable given the past) ----
        if cell == "N2":
            flip = rng.random((R, m)) > 0.99
            state = np.where(flip, 1 - state, state)
            pi = np.where(state == 1, TAU + 0.10, TAU)
        elif cell == "SPLIT":
            weak = ((np.floor(X[:, 0] * KCHK) + np.floor(X[:, 1] * KCHK)) % 2) == 0
            pi = np.repeat(np.where(weak, 0.72, 0.92)[:, None], m, axis=1)
        else:
            pi = np.full((R, m), base)
            if cell == "ALT" and t >= nu and t < DIP_END:
                pi[:, drop_rule] = pi_after
            weak = np.zeros(R, bool)

        U = rng.random(R)          # common label randomness, shared by methods
        if DELAY > 0 and DMODE == 'geom':
            GD = DRNG.geometric(1.0 / DELAY, size=R)   # per-case label delay, mean DELAY, independent of the data
        if SELECT != "all":
            V = rng.random(R)      # audit randomness, independent of (X, Y)
        for k in M.active:
            fired, J = first_match(X, lo, hi, M.active[k])
            M.ndef[k] += ~fired
            idx = np.nonzero(fired)[0]
            if idx.size == 0:
                continue
            Jf = J[idx]
            Z = (U[idx] < pi[idx, Jf]).astype(float)       # 1 = correct
            if SELECT == "all":
                O = np.ones(idx.size, bool)
            elif SELECT == "audit":       # approve rules (class 1) always labelled; others audited at random
                O = (cons[Jf] == 1) | (V[idx] < AUDIT_Q)
            else:                         # "biased": declined cases labelled only in the weak cells
                O = (cons[Jf] == 1) | weak[idx]
            M.fires[k][idx, Jf] += 1
            if cell == "ALT" and t >= nu:
                hit = Jf == drop_rule
                fires_after[k][idx[hit]] += 1
            if k == "modeA":
                f = 1.0 + M.lam[None, :] * (TAU - Z)[:, None]
                f = np.where(O[:, None], f, 1.0)
                M.WA[idx, Jf] *= f
                wealth = M.WA[idx, Jf].mean(1)
                thr = 1.0 / (ALPHA / m * GAMMA(M.epA[idx, Jf]))
                alarm = wealth >= thr
            elif k == "modeB":
                f = 1.0 + M.lam[None, :] * (TAU - Z)[:, None]
                M.SB[idx, Jf] = np.where(O[:, None], f * (M.SB[idx, Jf] + 1.0), M.SB[idx, Jf])
                stat = M.SB[idx, Jf].mean(1)
                thr = M.nB / (ALPHA / m * GAMMA(M.epB[idx, Jf]))
                alarm = stat >= thr
            elif k in ("modeM", "modeMs"):
                f = 1.0 + M.lam[None, :] * (TAU - Z)[:, None]
                M.kM[k][idx, Jf] += 1
                w = MIXW[k](M.kM[k][idx, Jf].astype(float))
                M.SM[k][idx, Jf] = f * (M.SM[k][idx, Jf] + w[:, None])
                stat = M.SM[k][idx, Jf].mean(1)
                thr = 1.0 / (ALPHA / m * GAMMA(M.epM[k][idx, Jf]))
                alarm = stat >= thr
            elif k in ("binom", "binomB", "binomT"):
                M.bn[k][idx, Jf] += 1
                M.bs[k][idx, Jf] += Z.astype(int)
                full = M.bn[k][idx, Jf] >= W_BIN
                alarm = full & (M.bs[k][idx, Jf] <= M.bcrit[k])
                reset = full
                M.bn[k][idx[reset], Jf[reset]] = 0
                M.bs[k][idx[reset], Jf[reset]] = 0
            elif k == "cs":
                i = M.cs_n[idx, Jf] + 1
                lam = np.sqrt(2 * np.log(m / ALPHA) / (M.cs_v[idx, Jf] * i * np.log(1 + i)))
                lam = np.minimum(lam, C / (1 - TAU))
                M.cs_W[idx, Jf] *= 1.0 + lam * (TAU - Z)
                mu = (M.cs_mu[idx, Jf] * i + Z) / (i + 1)
                v = (M.cs_v[idx, Jf] * i + (Z - mu) ** 2) / (i + 1)
                M.cs_n[idx, Jf], M.cs_mu[idx, Jf], M.cs_v[idx, Jf] = i, mu, v
                alarm = M.cs_W[idx, Jf] >= m / ALPHA
            elif k == "adwin":
                alarm = M.adw.update(idx * m + Jf, 1.0 - Z)
            elif k == "hddm":
                alarm = M.hddm.update(idx, Jf, 1.0 - Z)
            else:  # Page-Hinkley on error = 1 - Z ("ph" default threshold, "phT" size-matched)
                e = 1.0 - Z
                P = M.ph[k]
                n = P[0][idx, Jf] + 1
                mean = P[1][idx, Jf] + (e - P[1][idx, Jf]) / n
                s = PH_ALPHA * P[2][idx, Jf] + (e - mean - PH_DELTA)
                mn = np.minimum(P[3][idx, Jf], s)
                P[0][idx, Jf], P[1][idx, Jf], P[2][idx, Jf], P[3][idx, Jf] = n, mean, s, mn
                alarm = (n >= PH_MIN) & (s - mn > M.ph_thr[k])
            if DELAY > 0 and k in ("modeA", "modeB"):
                ep = M.epA if k == "modeA" else M.epB
                if DMODE == 'fixed':
                    Dk = np.full(idx.size, DELAY)
                elif DMODE == 'geom':
                    Dk = GD[idx]
                else:
                    Dk = np.where(Z == 0, DELAY, 0)
                ARR[k][idx, Jf] = np.maximum(ARR[k][idx, Jf], t + Dk)   # all labels of the epoch's firings so far
                new = alarm & (PEND[k][0][idx, Jf] < 0)
                PEND[k][0][idx[new], Jf[new]] = ARR[k][idx[new], Jf[new]]
                PEND[k][1][idx[new], Jf[new]] = ep[idx[new], Jf[new]]
                continue
            ai = idx[alarm]; aj = Jf[alarm]
            retire(k, ai, aj, t)
        if DELAY > 0:
            for k in ("modeA", "modeB"):
                if k not in M.active:
                    continue
                ep = M.epA if k == "modeA" else M.epB
                due = (PEND[k][0] == t)
                ok = due & (PEND[k][1] == ep) & M.active[k]
                PEND[k][0][due] = -1
                ai, aj = np.nonzero(ok)
                retire(k, ai, aj, t)
        if False:
            if ai.size:
                M.active[k][ai, aj] = False
                M.retired_at[k][ai, aj] = t
                if cell == "ALT":
                    d = aj == drop_rule
                    sel = ai[d]
                    if t >= nu:
                        first = detect_fire[k][sel] < 0
                        detect_fire[k][sel[first]] = fires_after[k][sel[first]]
                    else:
                        pre_false[k][sel] = True
                # restart affected monitors (CRR only; conservative overlap test)
                if k in ("modeA", "modeB", "modeM", "modeMs"):
                    for r_, j_ in zip(ai, aj):
                        aff = restart_mask[j_] & M.active[k][r_]
                        if k == "modeA":
                            M.WA[r_, aff] = 1.0; M.epA[r_, aff] += 1
                            if DELAY > 0: ARR[k][r_, aff] = -1
                        elif k == "modeB":
                            M.SB[r_, aff] = 0.0; M.epB[r_, aff] += 1
                            if DELAY > 0: ARR[k][r_, aff] = -1
                        else:   # new epoch: statistic and firing counter restart
                            M.SM[k][r_, aff] = 0.0; M.kM[k][r_, aff] = 0; M.epM[k][r_, aff] += 1
        if cell == "N4":
            fb = os.environ.get("FEEDBACK", "modeA")
            fired, J = first_match(X, lo, hi, M.active[fb])
            last_pred = np.where(fired, cons[J], 0)

    out = {"delay": DELAY, "delay_mode": DMODE, "select": SELECT, "audit_q": AUDIT_Q, "cell": cell, "m": m, "R": R, "T": T, "seed": seed, "tau": TAU, "alpha": ALPHA,
           "grid_k": GRID_K.tolist(), "c": C, "W_bin": W_BIN,
           "ph": [PH_DELTA, PH_THR, PH_ALPHA, PH_MIN], "methods": {}}
    for k in M.active:
        ret = M.retired_at[k] >= 0
        if cell == "ALT":
            others = np.delete(ret, drop_rule, axis=1)
            out["methods"][k] = {
                "detect": int((detect_fire[k] >= 0).sum()),
                "delays": detect_fire[k][detect_fire[k] >= 0].tolist(),
                "false_any": int((others.any(1) | pre_false[k]).sum()),
                "delays_all": detect_fire[k].tolist(),
                "ret_t_drop": M.retired_at[k][:, drop_rule].tolist(),
            }
        else:
            out["methods"][k] = {
                "runs_with_false": int(ret.any(1).sum()),
                "rule_retirements": int(ret.sum()),
                "rule_count": int(R * m),
                "def_share": float(M.ndef[k].mean() / T),
                "feedback": os.environ.get("FEEDBACK", "modeA") if cell == "N4" else None,
            }
    out["mean_fires_per_rule"] = M.fires[next(iter(M.fires))].mean(0).tolist()
    if cell == "ALT":
        out.update(nu=nu, drop_rule=int(drop_rule), pi_after=pi_after)
    return out


if __name__ == "__main__":
    cell, m, R, T, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    extra = {}
    if cell == "ALT":
        extra = dict(nu=int(sys.argv[6]), drop_rule=int(sys.argv[7]), pi_after=float(sys.argv[8]))
    t0 = time.time()
    res = run(cell, m, R, T, seed, **extra)
    res["seconds"] = round(time.time() - t0, 1)
    out_dir = os.environ.get("OUT", "results")
    os.makedirs(out_dir, exist_ok=True)
    tag = f"{cell}_m{m}" + (f"_nu{extra['nu']}" if extra else "")
    tag += os.environ.get("TAG", "")
    json.dump(res, open(f"{out_dir}/{tag}.json", "w"), indent=1)
    print(tag, res["seconds"], "s")
