"""
Per-rule ADWIN and HDDM-A detectors on each rule's error stream (1 = wrong decision).

ADWIN : Bifet & Gavalda (2007), ADWIN2 exponential histogram with river's defaults
        (delta 0.002, check every 32 updates, 5 buckets per row, minimum sub-window 5,
        grace period 10). Pure Python, so it runs on any laptop; it gives the same output
        as the C version used in the synthetic study (crr_sim/adwin.c).
HDDM-A: Frias-Blanco et al. (2015), A-test, one-sided (error increase), drift confidence 0.001.
Both alarm only on an increase in the error rate; neither uses the rule's floor.
"""
import math
import numpy as np

ADWIN_DELTA = 0.002
HDDM_DRIFT = 0.001
_MB, _MINW, _CLOCK, _GRACE = 5, 5.0, 32, 10


class _Win:
    __slots__ = ("rows", "width", "total", "tick")

    def __init__(self):
        self.rows = []          # rows[k] = list of bucket sums (size 2**k), oldest first
        self.width = 0.0
        self.total = 0.0
        self.tick = 0

    def insert(self, x):
        if not self.rows:
            self.rows.append([])
        self.rows[0].append(x)
        self.width += 1.0
        self.total += x
        k = 0
        while k < len(self.rows) and len(self.rows[k]) > _MB:
            r = self.rows[k]
            s = r[0] + r[1]
            del r[0:2]
            if k + 1 == len(self.rows):
                self.rows.append([])
            self.rows[k + 1].append(s)
            k += 1

    def drop_oldest(self):
        for k in range(len(self.rows) - 1, -1, -1):
            r = self.rows[k]
            if r:
                s = r.pop(0)
                self.width -= 2.0 ** k
                self.total -= s
                while self.rows and not self.rows[-1]:
                    self.rows.pop()
                return

    def update(self, x, delta):
        self.insert(x)
        self.tick += 1
        if self.tick % _CLOCK or self.width <= _GRACE:
            return False
        alarm = False
        reduce = True
        while reduce:
            reduce = False
            n0 = u0 = 0.0
            n1, u1 = self.width, self.total
            var = (self.total - self.total * self.total / self.width) / self.width
            dprime = math.log(2.0 * math.log(self.width) / delta)
            for k in range(len(self.rows) - 1, -1, -1):
                sz = 2.0 ** k
                for s in self.rows[k]:
                    n0 += sz; n1 -= sz; u0 += s; u1 -= s
                    if n1 < _MINW:
                        break
                    if n0 < _MINW:
                        continue
                    diff = u0 / n0 - u1 / n1
                    mrec = 1.0 / (n0 - _MINW + 1.0) + 1.0 / (n1 - _MINW + 1.0)
                    eps = math.sqrt(2.0 * mrec * var * dprime) + 2.0 / 3.0 * dprime * mrec
                    if abs(diff) >= eps:
                        reduce = True
                        if diff < 0:
                            alarm = True
                        self.drop_oldest()
                        break
                if reduce:
                    break
            if self.width <= _GRACE:
                break
        return alarm


class ADWIN:
    """Independent ADWIN windows for an (R x m) grid of rule streams."""
    def __init__(self, shape, delta=ADWIN_DELTA):
        self.w = [[_Win() for _ in range(shape[1])] for _ in range(shape[0])]
        self.delta = delta

    def update(self, r, j, err):
        return np.array([self.w[a][b].update(float(e), self.delta) for a, b, e in zip(r, j, err)], dtype=bool)


class HDDMA:
    """HDDM with the A-test (Hoeffding bound on averages), one-sided."""
    def __init__(self, shape, drift=HDDM_DRIFT):
        self.n = np.zeros(shape); self.c = np.zeros(shape)
        self.nmin = np.zeros(shape); self.cmin = np.zeros(shape)
        self.ln = math.log(1.0 / drift)      # window-update bounds
        self.ln2 = math.log(2.0 / drift)     # mean-increase test, as in River / Frias-Blanco et al.

    def update(self, r, j, err):
        n = self.n[r, j] + 1; c = self.c[r, j] + err
        nmin = self.nmin[r, j]; cmin = self.cmin[r, j]
        safe = np.where(nmin > 0, nmin, 1.0)
        upd = (nmin == 0) | (c / n + np.sqrt(self.ln / (2 * n)) <= cmin / safe + np.sqrt(self.ln / (2 * safe)))
        nmin = np.where(upd, n, nmin); cmin = np.where(upd, c, cmin)
        with np.errstate(divide="ignore", invalid="ignore"):
            cota = np.sqrt((n - nmin) / (nmin * n) / 2.0 * self.ln2)
            alarm = (n > nmin) & (c / n - cmin / nmin >= cota)
        self.n[r, j], self.c[r, j], self.nmin[r, j], self.cmin[r, j] = n, c, nmin, cmin
        return alarm
