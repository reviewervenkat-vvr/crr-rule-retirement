"""CRR and baseline monitors on a stream drawn from tabular files, vectorised over R replications.

Same update rules as the synthetic study (crr_sim.py), with a floor tau_j per rule.

Stream: idx[r, t] indexes a record of file fid[t]; each file f supplies
    M[f]  (N_f x m) antecedent membership,  C[f]  (N_f x m) rule-correctness.
Truth (optional): for file f, TM[f], TC[f] = membership/correctness of the records that
define the "true" precision of a rule under an active set:
    kind = "exact": the stream's own sampling pool (D2a)  -> pi = k / n
    kind = "ci"   : a disjoint reference split (D2b)      -> Clopper-Pearson label
Precision is recomputed whenever the file or a method's active set changes, so the
false/justified status of each retirement follows Definition 1 (path by path, per epoch).
"""
import math
import numpy as np
from scipy.stats import binom as _binom
from rules import region_counts, cp_interval
from detectors import ADWIN, HDDMA

GRID_K = np.array([0.05, 0.10, 0.20, 0.40])     # lambda * (1 - tau) values
C_CS = 0.5
W_BIN = 100
PH = dict(delta=0.005, thr=50.0, alpha=0.9999, min_n=30)
GAMMA = lambda e: 6.0 / (math.pi ** 2 * e ** 2)
MIX_C = 1.0 / 3.3878     # normaliser for the sensitivity weights c/(s ln^2(s+1)); 3.3878 bounds the sum from above
MIXW = {"modeM": lambda s: 1.0 / (s * (s + 1.0)), "modeMs": lambda s: MIX_C / (s * np.log(s + 1.0) ** 2)}
METHODS = ["none", "modeA", "modeB", "cs", "binomB", "binomT", "ph", "phT", "adwin", "hddm"]


def _crit(level, tau):
    """Per-rule critical count: reject if correct <= s, s largest with P(Bin(W, tau) <= s) <= level."""
    out = np.full(len(tau), -1)
    for j, tj in enumerate(tau):
        cdf = _binom.cdf(np.arange(W_BIN + 1), W_BIN, tj)
        ok = np.nonzero(cdf <= level)[0]
        out[j] = ok.max() if ok.size else -1
    return out


class Truth:
    def __init__(self, TM, TC, tau, kind):
        self.TM, self.TC, self.tau, self.kind = TM, TC, tau, kind
        self.cache = {}

    def status(self, f, active):
        """Returns (pi_hat (m,), below (m,) bool, ambiguous (m,) bool) for file f and an active set."""
        key = (f, active.tobytes())
        if key not in self.cache:
            k, n = region_counts(self.TM[f], self.TC[f], active)
            pi = np.where(n > 0, k / np.maximum(n, 1), np.nan)
            if self.kind == "exact":
                below = (n > 0) & (pi < self.tau)
                amb = np.zeros_like(below)
            else:
                lo, hi = cp_interval(k, n)
                below = (n > 0) & (hi < self.tau)
                amb = (n > 0) & ~below & (lo < self.tau)
            self.cache[key] = (pi, below, amb)
        return self.cache[key]


def run(M, C, idx, fid, tau, rmask, alpha=0.05, tuned=None, truth=None, methods=None, change_at=None,
        record_every=0):
    """Run all methods. Returns a dict of per-method results."""
    methods = methods or METHODS
    R, T = idx.shape
    m = len(tau)
    tuned = tuned or {"ph_thr": 45.7040778230028, "p_lvl": 0.00014714026853609156}   # from the synthetic N0 tuning
    lamk = GRID_K[None, :] / (1 - tau[:, None])          # (m x G) bets per rule
    lam_cap = C_CS / (1 - tau)
    act = {k: np.ones((R, m), bool) for k in methods}
    ret_t = {k: np.full((R, m), -1) for k in methods}
    ep = {k: np.ones((R, m), int) for k in methods}
    WA = np.ones((R, m, len(GRID_K))); SB = np.zeros((R, m, len(GRID_K)))
    base = lambda k: k[:-4] if k.endswith("_noR") else k                       # *_noR: same statistic, no restarts
    SM = {k: np.zeros((R, m, len(GRID_K))) for k in methods if base(k) in MIXW}     # change-time mixtures, no horizon
    kM = {k: np.zeros((R, m), int) for k in methods if base(k) in MIXW}             # firings since the epoch began
    SBx = {k: np.zeros((R, m, len(GRID_K))) for k in methods if k.startswith("modeB") and k != "modeB"}
    kBR = {k: np.zeros((R, m), int) for k in methods if k.startswith("modeBR")}     # Mode B-R: horizon n, renewal
    nBR = {k: int(k[6:]) for k in methods if k.startswith("modeBR")}
    bn = {k: np.zeros((R, m), int) for k in ("binomB", "binomT")}
    bs = {k: np.zeros((R, m), int) for k in ("binomB", "binomT")}
    crit = {"binomB": _crit(alpha / m, tau), "binomT": _crit(tuned["p_lvl"], tau)}
    php = {k: [np.zeros((R, m)) for _ in range(4)] for k in ("ph", "phT")}
    ph_thr = {"ph": PH["thr"], "phT": tuned["ph_thr"]}
    csW = np.ones((R, m)); csn = np.zeros((R, m)); csmu = np.full((R, m), 0.5); csv = np.full((R, m), 0.25)
    adw = ADWIN((R, m)) if "adwin" in methods else None
    hdd = HDDMA((R, m))
    fires = {k: np.zeros((R, m), int) for k in methods}
    fires_after = {k: np.zeros((R, m), int) for k in methods}
    EE = {k: np.zeros(R) for k in methods}
    # truth state per method: pi (R x m), epoch flags
    ar = np.arange(R)
    tr = {}
    if truth is not None:
        for k in methods:
            tr[k] = {"pi": np.zeros((R, m)), "below": np.zeros((R, m), bool), "amb": np.zeros((R, m), bool),
                     "viol": np.zeros((R, m), bool), "ambseen": np.zeros((R, m), bool)}
    log = {k: [] for k in methods}       # (r, j, t, status) status: false / justified / ambiguous / unknown

    def refresh(k, rows, f):
        for r in rows:
            pi, below, amb = truth.status(f, act[k][r])
            s = tr[k]
            s["pi"][r], s["below"][r], s["amb"][r] = pi, below, amb
            s["viol"][r] |= below & act[k][r]
            s["ambseen"][r] |= amb & act[k][r]

    cur_f = None
    for t in range(T):
        f = fid[t]
        if truth is not None and f != cur_f:
            for k in methods:
                refresh(k, range(R), f)
        cur_f = f
        Mt = M[f][idx[:, t]]            # R x m
        Ct = C[f][idx[:, t]]
        post = change_at is not None and t >= change_at
        for k in methods:
            eff = Mt & act[k]
            fired = eff.any(1)
            rows = np.nonzero(fired)[0]
            if rows.size == 0:
                continue
            J = np.argmax(eff[rows], axis=1)
            Z = Ct[rows, J].astype(float)
            fires[k][rows, J] += 1
            if post:
                fires_after[k][rows, J] += 1
            if truth is not None:
                pi = tr[k]["pi"][rows, J]
                EE[k][rows] += np.nan_to_num(np.maximum(tau[J] - pi, 0.0))
            if k == "none":
                continue
            tj = tau[J]
            if k == "modeA":
                WA[rows, J] *= 1.0 + lamk[J] * (tj - Z)[:, None]
                alarm = WA[rows, J].mean(1) >= 1.0 / (alpha / m * GAMMA(ep[k][rows, J]))
            elif k == "modeB":
                SB[rows, J] = (1.0 + lamk[J] * (tj - Z)[:, None]) * (SB[rows, J] + 1.0)
                alarm = SB[rows, J].mean(1) >= T / (alpha / m * GAMMA(ep[k][rows, J]))
            elif k in SBx:
                SBx[k][rows, J] = (1.0 + lamk[J] * (tj - Z)[:, None]) * (SBx[k][rows, J] + 1.0)
                nh = nBR.get(k, T)
                alarm = SBx[k][rows, J].mean(1) >= nh / (alpha / m * GAMMA(ep[k][rows, J]))
                if k in kBR:                         # renewal at the n-th firing without an alarm
                    kBR[k][rows, J] += 1
                    ex = (~alarm) & (kBR[k][rows, J] >= nh)
                    ri, rj = rows[ex], J[ex]
                    SBx[k][ri, rj] = 0.0; kBR[k][ri, rj] = 0; ep[k][ri, rj] += 1
                    if truth is not None and ri.size:       # a renewal opens a new epoch for Definition 1
                        tr[k]["viol"][ri, rj] = False; tr[k]["ambseen"][ri, rj] = False
                        refresh(k, np.unique(ri), f)     # re-mark rules that are below their floor in the new epoch
            elif base(k) in MIXW:
                kM[k][rows, J] += 1
                w = MIXW[base(k)](kM[k][rows, J].astype(float))
                SM[k][rows, J] = (1.0 + lamk[J] * (tj - Z)[:, None]) * (SM[k][rows, J] + w[:, None])
                alarm = SM[k][rows, J].mean(1) >= 1.0 / (alpha / m * GAMMA(ep[k][rows, J]))
            elif k in ("binomB", "binomT"):
                bn[k][rows, J] += 1; bs[k][rows, J] += Z.astype(int)
                full = bn[k][rows, J] >= W_BIN
                alarm = full & (bs[k][rows, J] <= crit[k][J])
                bn[k][rows[full], J[full]] = 0; bs[k][rows[full], J[full]] = 0
            elif k == "cs":
                i = csn[rows, J] + 1
                lm = np.minimum(np.sqrt(2 * np.log(m / alpha) / (csv[rows, J] * i * np.log(1 + i))), lam_cap[J])
                csW[rows, J] *= 1.0 + lm * (tj - Z)
                mu = (csmu[rows, J] * i + Z) / (i + 1)
                v = (csv[rows, J] * i + (Z - mu) ** 2) / (i + 1)
                csn[rows, J], csmu[rows, J], csv[rows, J] = i, mu, v
                alarm = csW[rows, J] >= m / alpha
            elif k == "adwin":
                alarm = adw.update(rows, J, 1.0 - Z)
            elif k == "hddm":
                alarm = hdd.update(rows, J, 1.0 - Z)
            else:
                e = 1.0 - Z
                P = php[k]
                n = P[0][rows, J] + 1
                mean = P[1][rows, J] + (e - P[1][rows, J]) / n
                s = PH["alpha"] * P[2][rows, J] + (e - mean - PH["delta"])
                mn = np.minimum(P[3][rows, J], s)
                P[0][rows, J], P[1][rows, J], P[2][rows, J], P[3][rows, J] = n, mean, s, mn
                alarm = (n >= PH["min_n"]) & (s - mn > ph_thr[k])
            ai, aj = rows[alarm], J[alarm]
            if ai.size == 0:
                continue
            for r, j in zip(ai, aj):
                if truth is None:
                    st = "unknown"
                elif tr[k]["viol"][r, j]:
                    st = "justified"
                elif tr[k]["ambseen"][r, j]:
                    st = "ambiguous"
                else:
                    st = "false"
                log[k].append((int(r), int(j), int(t), st, int(fires_after[k][r, j])))
                act[k][r, j] = False
                ret_t[k][r, j] = t
                if k in ("modeA", "modeB") or k in MIXW or k in kBR:
                    aff = rmask[j] & act[k][r]
                    if k == "modeA":
                        WA[r, aff] = 1.0
                    elif k == "modeB":
                        SB[r, aff] = 0.0
                    elif k in kBR:
                        SBx[k][r, aff] = 0.0; kBR[k][r, aff] = 0
                    else:                                # new epoch: statistic and firing counter restart
                        SM[k][r, aff] = 0.0; kM[k][r, aff] = 0
                    ep[k][r, aff] += 1
                    if truth is not None:          # new epoch: Definition 1 restarts its check
                        tr[k]["viol"][r, aff] = False; tr[k]["ambseen"][r, aff] = False
            if truth is not None:
                refresh(k, np.unique(ai), f)
    out = {}
    for k in methods:
        out[k] = {"log": log[k], "EE": EE[k].tolist(), "fires": fires[k].tolist(),
                  "fires_after": fires_after[k].tolist(), "retired_at": ret_t[k].tolist()}
    return out
