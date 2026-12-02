"""
Issue 4 (external review): heterogeneous rule regions, inherited traffic and restarts.

Inputs are cells of a G x G grid on [0,1]^2, drawn uniformly. Each cell has its own
precision p_t(c), so a rule's precision depends on which cells are routed to it.
When an earlier rule is retired, its cells move to later rules and their precision
changes. Truth is exact: pi_{j,t} = mean of p_t over the cells routed to j under the
current active set (all cells are equally likely).

Cells
  HET0 : heterogeneous block field, no change. Rules that start below the floor are
         retired (justified); their traffic moves to later rules.
  HET1 : HET0 field plus a local patch of blocks that degrades at step NU.
  ADV  : constructed case. Rule j falls below its floor first; the earlier, overlapping
         rule i falls later and is retired; j then inherits high-precision cells and is
         healthy again. Parameter DELTA = steps between j's drop and i's drop.

False retirement is evaluated two ways:
  own  : Definition 1 with the method's own epochs (restart methods: conservative
         restart set; methods without restarts: one epoch from step 0).
  comp : Definition 1 with composition epochs (a new epoch for j whenever an earlier
         overlapping rule is retired), i.e. "retired while healthy since its region
         last changed". For Mode A / Mode B with restarts, own == comp.

Usage: python crr_het.py CELL RB_SEEDS R T SEED [DELTA]  -> $OUT/HET_<CELL>[_d<DELTA>].json
"""
import json, math, os, sys, time
import numpy as np
from scipy.stats import binom as _binom
from detectors import ADWIN, HDDMA
from crr_sim import make_rule_base, first_match, TUNED, W_BIN, PH_DELTA, PH_ALPHA, PH_MIN

TAU, C, ALPHA = 0.80, 0.5, 0.05
_GS = os.environ.get("GAMMA_SCHED", "pi2")
GAMMA = {"pi2": lambda e: 6.0 / (math.pi ** 2 * e ** 2),
         "harm": lambda e: 1.0 / (e * (e + 1.0)),
         "geom": lambda e: 0.5 ** e}[_GS]
G = 80                     # cells per axis
NB = 8                     # blocks per axis (each block = 10 x 10 cells)
P_GOOD, P_BAD, Q_GOOD = 0.93, 0.60, 0.80
P_DRIFT = 0.50
GRID_K = np.array([0.05, 0.10, 0.20, 0.40])
METHODS = ["modeA", "modeA_noR", "modeA_exact", "modeA_all", "modeB", "modeB_noR", "modeB_exact", "modeB_all", "cs", "binomT", "phT", "adwin", "hddm"]
if os.environ.get("METHODS"):
    METHODS = os.environ["METHODS"].split(",")
RESTARTS = {"modeA", "modeA_exact", "modeA_all", "modeB", "modeB_exact", "modeB_all"}
POLICY = lambda k: ("none" if (k.endswith("_noR") or k not in RESTARTS) else "exact" if k.endswith("_exact") else "all" if k.endswith("_all") else "cons")

cx = (np.arange(G) + 0.5) / G
CELLS = np.stack(np.meshgrid(cx, cx, indexing="ij"), -1).reshape(-1, 2)   # (G*G, 2)
BLOCK = (np.minimum((CELLS * NB).astype(int), NB - 1) * [NB, 1]).sum(1)     # block id per cell


def crit(level):
    s = -1
    for k in range(W_BIN + 1):
        if _binom.cdf(k, W_BIN, TAU) <= level:
            s = k
        else:
            break
    return s


def make_cell(cell, rb_seed, delta=0):
    """Return lo, hi, ov, phases = [(start_step, p_cells)]."""
    rng = np.random.default_rng(50_000 + rb_seed)
    if cell in ("HET0", "HET1"):
        m = 20
        lo, hi, _, ov = make_rule_base(m, 7_000 + rb_seed)
        pb = np.where(rng.random(NB * NB) < Q_GOOD, P_GOOD, P_BAD)
        p0 = pb[BLOCK]
        phases = [(0, p0)]
        if cell == "HET1":
            bx, by = rng.integers(0, NB - 2, size=2)          # 3 x 3 block patch
            patch = np.zeros((NB, NB), bool); patch[bx:bx + 3, by:by + 3] = True
            p1 = np.where(patch.reshape(-1)[BLOCK], P_DRIFT, p0)
            phases.append((NU_HET1, p1))
        return lo, hi, ov, phases
    if cell in ("ADVa", "ADVb"):
        # rule 0 = i, rule 1 = j, rule 2 = filler; overlap O = [a, 0.5] x [0, 1]
        # ADVa: O is 20% of j's box, j's own part 0.77 -> j at 0.812 after inheriting O
        # ADVb: O is 40% of j's box, j's own part 0.72 -> j at 0.824 after inheriting O
        a, b, pj = (0.4, 0.9, 0.77) if cell == "ADVa" else (0.3, 0.8, 0.72)
        lo = np.array([[0.0, 0.0], [a, 0.0], [b, 0.0]])
        hi = np.array([[0.5, 1.0], [b, 1.0], [1.0, 1.0]])
        ov = np.all((lo[:, None, :] <= hi[None, :, :]) & (lo[None, :, :] <= hi[:, None, :]), axis=2)
        x = CELLS[:, 0]
        base = np.full(len(CELLS), 0.90)
        own_i, O, own_j = x < a, (x >= a) & (x < 0.5), (x >= 0.5) & (x < b)
        p1 = base.copy(); p1[O] = 0.98; p1[own_j] = pj             # j falls
        p2 = p1.copy(); p2[own_i] = 0.40                           # i falls later
        return lo, hi, ov, [(0, base), (NU_ADV, p1), (NU_ADV + delta, p2)]
    raise ValueError(cell)


def truth(mem, act, p):
    """Exact precision of each rule under active mask act (R, m) and cell field p."""
    R, m = act.shape
    out = np.full((R, m), np.nan)
    for r in range(R):
        eff = mem & act[r]
        f = eff.any(1)
        J = np.argmax(eff, 1)[f]
        n = np.bincount(J, minlength=m)
        s = np.bincount(J, weights=p[f], minlength=m)
        with np.errstate(invalid="ignore", divide="ignore"):
            out[r] = np.where(n > 0, s / n, np.nan)
    return out


def run_one(cell, rb_seed, R, T, seed, delta=0):
    rng = np.random.default_rng(seed)
    lo, hi, ov, phases = make_cell(cell, rb_seed, delta)
    m = len(lo)
    mem = np.all((CELLS[:, None, :] >= lo[None]) & (CELLS[:, None, :] <= hi[None]), axis=2)
    restart_mask = ov & np.triu(np.ones((m, m), bool), 1)
    lam = GRID_K / (1 - TAU); Gk = len(lam)
    bc = crit(TUNED["p_lvl"])
    ph_starts = [s for s, _ in phases]

    act = {k: np.ones((R, m), bool) for k in METHODS}
    W = {k: np.ones((R, m, Gk)) for k in METHODS if k.startswith("modeA")}
    SB = {k: np.zeros((R, m, Gk)) for k in METHODS if k.startswith("modeB")}; ep = {k: np.ones((R, m), int) for k in METHODS}
    bn = np.zeros((R, m), int); bs = np.zeros((R, m), int)
    P = [np.zeros((R, m)) for _ in range(4)]
    csW = np.ones((R, m)); csn = np.zeros((R, m)); csmu = np.full((R, m), 0.5); csv = np.full((R, m), 0.25)

    p_cur = phases[0][1]
    pi = {k: truth(mem, act[k], p_cur) for k in METHODS}
    # running minimum of pi over the current epoch (nan = rule never fires: treat as healthy)
    mn_own = {k: np.nan_to_num(pi[k], nan=1.0).copy() for k in METHODS}
    mn_comp = {k: np.nan_to_num(pi[k], nan=1.0).copy() for k in METHODS}
    rec = {k: {"own": np.zeros((R, m), bool), "comp": np.zeros((R, m), bool),
               "just": np.zeros((R, m), bool), "cur": np.zeros((R, m), bool), "curpi": np.full((R, m), np.nan),
               "t": np.full((R, m), -1, int)} for k in METHODS}
    EE = {k: np.zeros(R) for k in METHODS}; serr = {k: np.zeros(R) for k in METHODS}; ndef = {k: np.zeros(R) for k in METHODS}
    n_restart_events = {k: 0 for k in METHODS}
    init_below = (np.nan_to_num(pi[METHODS[0]][0], nan=1.0) < TAU)

    adw = ADWIN(R * m); hdd = HDDMA((R, m))
    for t in range(T):
        if t in ph_starts and t > 0:
            p_cur = phases[len(ph_starts) - 1 - ph_starts[::-1].index(t)][1]   # last phase starting at t
            for k in METHODS:
                pi[k] = truth(mem, act[k], p_cur)
                v = np.nan_to_num(pi[k], nan=1.0)
                mn_own[k] = np.minimum(mn_own[k], v); mn_comp[k] = np.minimum(mn_comp[k], v)
        c = rng.integers(0, len(CELLS), size=R)
        X = CELLS[c]
        U = rng.random(R)
        Zc = (U < p_cur[c]).astype(float)
        for k in METHODS:
            fired, J = first_match(X, lo, hi, act[k])
            ndef[k] += ~fired
            idx = np.nonzero(fired)[0]
            if idx.size == 0:
                continue
            Jf = J[idx]; Z = Zc[idx]
            serr[k][idx] += 1.0 - p_cur[c[idx]]
            pj = pi[k][idx, Jf]
            bad = pj < TAU
            EE[k][idx[bad]] += TAU - pj[bad]
            if k.startswith("modeA"):
                Wk = W[k]
                Wk[idx, Jf] *= 1.0 + lam[None, :] * (TAU - Z)[:, None]
                alarm = Wk[idx, Jf].mean(1) >= 1.0 / (ALPHA / m * GAMMA(ep[k][idx, Jf]))
            elif k.startswith("modeB"):
                Sk = SB[k]
                Sk[idx, Jf] = (1.0 + lam[None, :] * (TAU - Z)[:, None]) * (Sk[idx, Jf] + 1.0)
                alarm = Sk[idx, Jf].mean(1) >= T / (ALPHA / m * GAMMA(ep[k][idx, Jf]))
            elif k == "binomT":
                bn[idx, Jf] += 1; bs[idx, Jf] += Z.astype(int)
                full = bn[idx, Jf] >= W_BIN
                alarm = full & (bs[idx, Jf] <= bc)
                bn[idx[full], Jf[full]] = 0; bs[idx[full], Jf[full]] = 0
            elif k == "cs":
                i = csn[idx, Jf] + 1
                lm = np.minimum(np.sqrt(2 * np.log(m / ALPHA) / (csv[idx, Jf] * i * np.log(1 + i))), C / (1 - TAU))
                csW[idx, Jf] *= 1.0 + lm * (TAU - Z)
                mu = (csmu[idx, Jf] * i + Z) / (i + 1)
                v = (csv[idx, Jf] * i + (Z - mu) ** 2) / (i + 1)
                csn[idx, Jf], csmu[idx, Jf], csv[idx, Jf] = i, mu, v
                alarm = csW[idx, Jf] >= m / ALPHA
            elif k == "adwin":
                alarm = adw.update(idx * m + Jf, 1.0 - Z)
            elif k == "hddm":
                alarm = hdd.update(idx, Jf, 1.0 - Z)
            elif k == "phT":
                e = 1.0 - Z
                n = P[0][idx, Jf] + 1
                mean = P[1][idx, Jf] + (e - P[1][idx, Jf]) / n
                s = PH_ALPHA * P[2][idx, Jf] + (e - mean - PH_DELTA)
                mnn = np.minimum(P[3][idx, Jf], s)
                P[0][idx, Jf], P[1][idx, Jf], P[2][idx, Jf], P[3][idx, Jf] = n, mean, s, mnn
                alarm = (n >= PH_MIN) & (s - mnn > TUNED["ph_thr"])
            ai, aj = idx[alarm], Jf[alarm]
            if not ai.size:
                continue
            for r_, j_ in zip(ai, aj):
                rk = rec[k]
                rk["t"][r_, j_] = t
                rk["own"][r_, j_] = mn_own[k][r_, j_] >= TAU
                rk["comp"][r_, j_] = mn_comp[k][r_, j_] >= TAU
                rk["just"][r_, j_] = mn_comp[k][r_, j_] < TAU
                cp_ = pi[k][r_, j_]
                rk["curpi"][r_, j_] = cp_
                rk["cur"][r_, j_] = (not np.isnan(cp_)) and cp_ >= TAU
                eff0 = mem & act[k][r_]; f0 = eff0.any(1); own0 = np.where(f0, np.argmax(eff0, 1), -1)
                act[k][r_, j_] = False
                eff1 = mem & act[k][r_]; f1 = eff1.any(1); own1 = np.where(f1, np.argmax(eff1, 1), -1)
                exact = np.zeros(m, bool)
                moved = own0 != own1
                exact[np.unique(own1[moved & f1])] = True
                exact &= act[k][r_]
                pol = POLICY(k)
                if pol == "cons":
                    aff = restart_mask[j_] & act[k][r_]
                elif pol == "exact":
                    aff = exact.copy()
                elif pol == "all":
                    aff = act[k][r_].copy()
                else:
                    aff = np.zeros(m, bool)
                if aff.any():
                    n_restart_events[k] += 1
                if k.startswith("modeA") and pol != "none":
                    W[k][r_, aff] = 1.0
                elif k.startswith("modeB") and pol != "none":
                    SB[k][r_, aff] = 0.0
                if pol != "none":
                    ep[k][r_, aff] += 1
                newpi = truth(mem, act[k][r_:r_ + 1], p_cur)[0]
                pi[k][r_] = newpi
                v = np.nan_to_num(newpi, nan=1.0)
                # composition epochs (exact region changes) restart for every method
                mn_comp[k][r_, exact] = v[exact]
                mn_comp[k][r_, ~exact] = np.minimum(mn_comp[k][r_, ~exact], v[~exact])
                if pol != "none":
                    mn_own[k][r_, aff] = v[aff]
                    mn_own[k][r_, ~aff] = np.minimum(mn_own[k][r_, ~aff], v[~aff])
                else:
                    mn_own[k][r_] = np.minimum(mn_own[k][r_], v)
    res = {}
    for k in METHODS:
        rk = rec[k]; ret = rk["t"] >= 0
        res[k] = {"runs_false_own": int((rk["own"] & ret).any(1).sum()),
                  "runs_false_comp": int((rk["comp"] & ret).any(1).sum()),
                  "false_own_total": int((rk["own"] & ret).sum()),
                  "false_comp_total": int((rk["comp"] & ret).sum()),
                  "just_total": int((rk["just"] & ret).sum()),
                  "restart_events": n_restart_events[k],
                  "runs_false_cur": int((rk["cur"] & ret).any(1).sum()),
                  "false_cur_total": int((rk["cur"] & ret).sum()),
                  "just_cur_total": int((~rk["cur"] & ret).sum()),
                  "EE_mean": float(EE[k].mean()), "serr_mean": float(serr[k].mean() / T), "def_share": float(ndef[k].mean() / T),
                  "ret_t": rk["t"].tolist() if cell.startswith("ADV") else None}
    return {"m": m, "init_below": int(init_below.sum()), "methods": res}


NU_HET1 = 5000
NU_ADV = 2000

if __name__ == "__main__":
    cell = sys.argv[1]; S, R, T, seed = (int(a) for a in sys.argv[2:6])
    delta = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    t0 = time.time()
    agg = {"cell": cell, "rb_seeds": S, "R": R, "T": T, "seed": seed, "delta": delta,
           "tau": TAU, "alpha": ALPHA, "per_rb": []}
    for s in range(S):
        out = run_one(cell, s, R, T, seed + 1000 * s, delta)
        agg["per_rb"].append(out)
        print(cell, s, {k: (v["runs_false_own"], v["runs_false_comp"], v["just_total"]) for k, v in out["methods"].items()}, flush=True)
    agg["seconds"] = round(time.time() - t0, 1)
    od = os.environ.get("OUT", "results_p1"); os.makedirs(od, exist_ok=True)
    tag = f"HET_{cell}" + (f"_d{delta}" if cell.startswith("ADV") else "")
    json.dump(agg, open(f"{od}/{tag}.json", "w"))
    print(tag, agg["seconds"], "s")
