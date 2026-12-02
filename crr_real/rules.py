"""Rule learner, floors, membership and restart sets for CRR on tabular data.

Rule base: an ordered (first-match) decision list of crisp, single-class rules.
Each antecedent is a conjunction of at most MAX_LIT literals of the form
    x_f <= t,  x_f > t   (numeric features; t from training quantiles)
    x_f == v             (categorical features)
so every antecedent is an axis-aligned box [lo, hi] in feature space, and the
intersection of two antecedents can be tested exactly.

Learner: greedy sequential covering (CN2-style ordered list). On the records not
yet covered, grow one rule per class by adding the literal that most improves
the Laplace precision (pos + 1) / (cov + 2), subject to a minimum coverage; keep
the better of the two; remove the records it covers; repeat. The records left
at the end go to an unmonitored default rule (majority class).

Floors: tau_j = clip(CP_lower(k_j, n_j; 1 - beta) - delta, tau_min, tau_max),
where k_j / n_j is rule j's precision on a validation split, measured on its
first-match region in the full rule base (Section 4.1 of the paper).
"""
import numpy as np
from scipy.stats import beta as _beta

MAX_LIT = 3
N_THR = 19            # thresholds at the 5%, 10%, ..., 95% quantiles
MIN_GAIN = 0.005


def cp_lower(k, n, conf=0.95):
    k, n = np.asarray(k, float), np.asarray(n, float)
    out = np.zeros_like(k)
    ok = (k > 0) & (n > 0)
    out[ok] = _beta.ppf(1 - conf, k[ok], n[ok] - k[ok] + 1)
    return out


def cp_interval(k, n, conf=0.95):
    a = (1 - conf) / 2
    k, n = np.asarray(k, float), np.asarray(n, float)
    lo = np.where(k > 0, _beta.ppf(a, np.maximum(k, 1e-9), n - k + 1), 0.0)
    hi = np.where(k < n, _beta.ppf(1 - a, k + 1, np.maximum(n - k, 1e-9)), 1.0)
    lo = np.where(n > 0, lo, 0.0); hi = np.where(n > 0, hi, 1.0)
    return lo, hi


def _literals(X, cat, min_cov):
    """Return literal list [(f, op, t)] and their boolean masks (L x n)."""
    lits, masks = [], []
    n = X.shape[0]
    for f in range(X.shape[1]):
        col = X[:, f]
        if cat[f]:
            vals, cnt = np.unique(col, return_counts=True)
            for v, c in zip(vals, cnt):
                if c >= min_cov:
                    lits.append((f, "==", float(v))); masks.append(col == v)
        else:
            qs = np.unique(np.quantile(col, np.linspace(0.05, 0.95, N_THR)))
            for t in qs:
                for op, mk in (("<=", col <= t), (">", col > t)):
                    c = int(mk.sum())
                    if min_cov <= c <= n - min_cov:
                        lits.append((f, op, float(t))); masks.append(mk)
    return lits, np.array(masks)


def _grow(Lf, ys_c, cur, min_cov):
    """Greedy growth for one class. Lf: (L x n) float32 masks; ys_c: (n,) float32 indicator of class c;
    cur: (n,) bool records still uncovered. Returns (chosen literal indices, mask, laplace)."""
    chosen, mask = [], cur.copy()
    best = (float((ys_c * mask).sum()) + 1) / (float(mask.sum()) + 2)
    for _ in range(MAX_LIT):
        mf = mask.astype(np.float32)
        cov = Lf @ mf
        pos = Lf @ (mf * ys_c)
        lap = (pos + 1) / (cov + 2)
        lap[cov < min_cov] = -1
        if chosen:
            lap[chosen] = -1
        i = int(np.argmax(lap))
        if lap[i] < best + MIN_GAIN:
            break
        chosen.append(i); best = float(lap[i]); mask = mask & (Lf[i] > 0)
    return chosen, mask, best


def learn_rules(X, y, cat, m_max=15, min_cov_frac=0.03, max_train=50000, seed=0):
    """Learn an ordered decision list. Returns dict with lo, hi (m x d), cons (m,), default class, literals."""
    rng = np.random.default_rng(seed)
    if X.shape[0] > max_train:
        sel = rng.choice(X.shape[0], max_train, replace=False)
        X, y = X[sel], y[sel]
    n, d = X.shape
    min_cov = max(30, int(min_cov_frac * n))
    lits, masks = _literals(X, cat, min_cov)
    Lf = masks.astype(np.float32)
    cur = np.ones(n, bool)
    rules = []
    while len(rules) < m_max and cur.sum() >= 2 * min_cov:
        maj = float(y[cur].mean())
        cand = []
        for c in (0, 1):
            ch, mk, lap = _grow(Lf, (y == c).astype(np.float32), cur, min_cov)
            base = maj if c == 1 else 1 - maj
            if ch and lap > base + MIN_GAIN:
                cand.append((lap, c, ch, mk))
        if not cand:
            break
        lap, c, ch, mk = max(cand, key=lambda z: z[0])
        lo = np.full(d, -np.inf); hi = np.full(d, np.inf)
        for i in ch:
            f, op, t = lits[i]
            if op == "<=":
                hi[f] = min(hi[f], t)
            elif op == ">":
                lo[f] = max(lo[f], np.nextafter(t, np.inf))
            else:
                lo[f] = max(lo[f], t); hi[f] = min(hi[f], t)
        rules.append((lo, hi, c, [lits[i] for i in ch]))
        cur = cur & ~mk
    default = int(round(float(y[cur].mean()))) if cur.any() else int(round(float(y.mean())))
    return {"lo": np.array([r[0] for r in rules]), "hi": np.array([r[1] for r in rules]),
            "cons": np.array([r[2] for r in rules], int), "default": default,
            "literals": [r[3] for r in rules]}


def membership(rb, X):
    """(n x m) bool: record i satisfies the antecedent of rule j (ignoring order)."""
    return np.all((X[:, None, :] >= rb["lo"][None]) & (X[:, None, :] <= rb["hi"][None]), axis=2)


def correctness(rb, y):
    """(n x m) bool: rule j's consequent equals the label of record i."""
    return y[:, None] == rb["cons"][None, :]


def route(mem, active):
    """First-match routing of all records under an active set. Returns J (n,), -1 = default."""
    eff = mem & active[None, :]
    J = np.argmax(eff, axis=1)
    return np.where(eff.any(1), J, -1)


def region_counts(mem, corr, active):
    """k_j, n_j: correct and total records routed to each rule under the active set."""
    J = route(mem, active)
    m = mem.shape[1]
    ok = J >= 0
    n = np.bincount(J[ok], minlength=m).astype(float)
    k = np.bincount(J[ok], weights=corr[np.nonzero(ok)[0], J[ok]].astype(float), minlength=m)
    return k, n


def floors(rb, Xv, yv, beta=0.05, delta=0.02, tau_min=0.5, tau_max=0.95):
    mem, corr = membership(rb, Xv), correctness(rb, yv)
    k, n = region_counts(mem, corr, np.ones(mem.shape[1], bool))
    tau = np.clip(cp_lower(k, n, 1 - beta) - delta, tau_min, tau_max)
    return tau, k, n


def restart_mask(rb):
    """Conservative restart sets: D[r, j] = j later than r and antecedent boxes intersect."""
    lo, hi = rb["lo"], rb["hi"]
    m = lo.shape[0]
    ov = np.all((lo[:, None, :] <= hi[None, :, :]) & (lo[None, :, :] <= hi[:, None, :]), axis=2)
    return ov & np.triu(np.ones((m, m), bool), 1)


def describe(rb, names):
    out = []
    for j, lits in enumerate(rb["literals"]):
        txt = " AND ".join(f"{names[f]} {op} {t:g}" for f, op, t in lits)
        out.append(f"R{j}: IF {txt} THEN {rb['cons'][j]}")
    out.append(f"DEFAULT: {rb['default']}")
    return out
