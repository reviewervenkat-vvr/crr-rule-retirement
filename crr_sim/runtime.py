"""Per-label runtime of a single-stream (non-vectorised) CRR implementation.

Measures, for m = 20 rules and a 4-point bet grid, the time per label of
  (a) first-match routing alone,
  (b) routing + Mode A update,
  (c) routing + Mode B update,
  (d) routing + Mode A + conformal input diagnostic (bisect ranking, histogram bets).
Pure Python 3, one core. Writes results_v3/runtime.json.
"""
import bisect, json, math, os, platform, random, sys, time, tracemalloc
from crr_sim import make_rule_base

TAU, ALPHA, M = 0.80, 0.05, 20
LAM = [k / (1 - TAU) for k in (0.05, 0.10, 0.20, 0.40)]
N = 200_000
lo, hi, cons, ov = make_rule_base(M, 1000 + M)
lo, hi = lo.tolist(), hi.tolist()
THR = 1.0 / (ALPHA / M * 6 / math.pi ** 2)


def route(x, active):
    for j in range(M):
        if active[j] and lo[j][0] <= x[0] <= hi[j][0] and lo[j][1] <= x[1] <= hi[j][1]:
            return j
    return -1


def bench(kind, seed=0):
    rnd = random.Random(seed)
    active = [True] * M
    W = [[1.0] * 4 for _ in range(M)]
    S = [[0.0] * 4 for _ in range(M)]
    scores = [[] for _ in range(M)]
    Hc = [[[1.0] * 10 for _ in range(2)] for _ in range(M)]
    logM = [[0.0, 0.0] for _ in range(M)]
    xs = [(rnd.random(), rnd.random()) for _ in range(N)]
    zs = [1.0 if rnd.random() < 0.85 else 0.0 for _ in range(N)]
    tracemalloc.start()
    t0 = time.perf_counter()
    for x, z in zip(xs, zs):
        j = route(x, active)
        if j < 0 or kind == "route":
            continue
        if kind in ("A", "A+diag"):
            w = W[j]
            for g in range(4):
                w[g] *= 1.0 + LAM[g] * (TAU - z)
            if sum(w) / 4 >= THR:
                active[j] = False
        elif kind == "B":
            s = S[j]
            for g in range(4):
                s[g] = (1.0 + LAM[g] * (TAU - z)) * (s[g] + 1.0)
            if sum(s) / 4 >= N * THR:
                active[j] = False
        if kind == "A+diag":
            sc = (x[0] - lo[j][0]) / (hi[j][0] - lo[j][0])
            L = scores[j]
            gt = len(L) - bisect.bisect_right(L, sc)
            bisect.insort(L, sc)
            p = (gt + rnd.random()) / len(L)
            b = min(int(p * 10), 9)
            for d, disc in enumerate((0.98, 0.995)):
                h = Hc[j][d]
                logM[j][d] += math.log(10 * h[b] / sum(h))
                for q in range(10):
                    h[q] *= disc
                h[b] += 1.0
    dt = time.perf_counter() - t0
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"us_per_label": dt / N * 1e6, "peak_kib": peak / 1024}


if __name__ == "__main__":
    out = {"N": N, "m": M, "grid": 4, "python": sys.version.split()[0], "machine": platform.machine(),
           "cpu_count": os.cpu_count()}
    for k in ("route", "A", "B", "A+diag"):
        reps = [bench(k, s) for s in range(3)]
        out[k] = {"us_per_label_median": sorted(r["us_per_label"] for r in reps)[1],
                  "peak_kib_max": max(r["peak_kib"] for r in reps)}
        print(k, out[k])
    os.makedirs("results_v3", exist_ok=True)
    json.dump(out, open("results_v3/runtime.json", "w"), indent=1)
